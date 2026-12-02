package me.xjqsh;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;

/**
 * Copies the gun pack from inside this jar into the game's "tacz" folder, where every TaCZ version
 * (original 1.1.4, 1.1.8, 1.2.0 and Reforged) scans for gun packs.
 * TaCZ's own export API cannot read resources of other mods on newer loaders, so the mod does it itself.
 * The build writes an index file that lists every file of the pack.
 * The settings decide what is copied: the pack can be switched off (its folder is removed), recipes can be
 * left out, the attachment lists can be left out, and gun files get the chosen damage.
 */
public final class PackExporter {
    static final String JAR_ROOT = "/assets/tacz_fallout/custom/";
    static final String PACK_NAME = "fallout_gunpack";
    static final String GUN_DATA = "data/tacz_fallout/data/guns/";
    static final String GUN_DATA_END = "_data.json";
    /** One small file per gun, ammo and attachment; its name is the item id. */
    static final String INDEX = "data/tacz_fallout/index/";
    /** The per-gun lists of allowed attachments; TaCZ allows nothing on a gun without one. */
    static final String ATTACHMENT_TAGS = "data/tacz_fallout/tacz_tags/attachments/allow_attachments/";
    static final Pattern AMMO_AMOUNT = Pattern.compile("\"ammo_amount\"\\s*:\\s*(\\d+)");
    static final Pattern FIRE_MODE = Pattern.compile("\"fire_mode\"\\s*:\\s*\\[(?:\\s|//[^\\n]*)*\"(\\w+)\"");
    static final Pattern RECIPE =Pattern.compile("data/tacz_fallout/recipes?/([^/]+)/.+");

    private PackExporter() {
    }

    /** Forge, Fabric and Quilt: settings from the plain config file, then the pack. */
    public static Settings exportWithConfigFile(Path gameDir) {
        Path file = gameDir.resolve("config").resolve(Settings.FILE_NAME);
        Settings settings = PlainConfig.load(file, new Settings(gunDefaults()));
        export(gameDir, settings);
        return settings;
    }

    /** Every gun of the pack with its close-range damage (what TaCZ's tooltip shows); empty if unreadable. */
    public static Map<String, Double> gunDefaults() {
        Map<String, Double> guns = new LinkedHashMap<>();
        try {
            for (String file : readIndex()) {
                String gun = gunId(file);
                double damage = gun == null ? -1 : GunDamage.closeRangeDamage(readText(file));
                if (damage >= 0) {
                    guns.put(gun, damage);
                }
            }
        } catch (IOException | RuntimeException e) {
            System.err.println("[Fallout Gunpack] Could not read the gun list, damage settings are left out: " + e);
        }
        return guns;
    }

    /** The ids (without namespace) of every item of one kind in the pack: "guns", "ammo" or "attachments". */
    public static List<String> itemIds(String kind) {
        String prefix = INDEX + kind + "/";
        List<String> ids = new ArrayList<>();
        try {
            for (String file : readIndex()) {
                if (file.startsWith(prefix) && file.endsWith(".json")) {
                    ids.add(file.substring(prefix.length(), file.length() - ".json".length()));
                }
            }
        } catch (IOException | RuntimeException e) {
            System.err.println("[Fallout Gunpack] Could not read the " + kind + " list: " + e);
        }
        return ids;
    }

    /** The magazine size of a gun (its "ammo_amount" in the gun data); 0 if unreadable. */
    public static int ammoAmount(String gun) {
        try {
            Matcher matcher = AMMO_AMOUNT.matcher(readText(GUN_DATA + gun + GUN_DATA_END));
            return matcher.find() ? Integer.parseInt(matcher.group(1)) : 0;
        } catch (IOException | RuntimeException e) {
            System.err.println("[Fallout Gunpack] Could not read the magazine size of " + gun + ": " + e);
            return 0;
        }
    }

    /**
     * The fire mode a gun starts in: the first entry of its "fire_mode" list, as the name of TaCZ's FireMode
     * constant (AUTO, SEMI or BURST). TaCZ's gun builder leaves it unknown otherwise ("Unknown fire mode").
     */
    public static String fireMode(String gun) {
        try {
            Matcher matcher = FIRE_MODE.matcher(readText(GUN_DATA + gun + GUN_DATA_END));
            if (matcher.find()) {
                return matcher.group(1).toUpperCase(java.util.Locale.ROOT);
            }
        } catch (IOException | RuntimeException e) {
            System.err.println("[Fallout Gunpack] Could not read the fire mode of " + gun + ": " + e);
        }
        return "SEMI";
    }

    public static void export(Path gameDir, Settings settings) {
        Path target = gameDir.resolve("tacz").resolve(PACK_NAME).toAbsolutePath();
        try {
            if (!settings.packEnabled()) {
                deleteFolder(target);
                System.out.println("[Fallout Gunpack] Switched off in the settings: removed " + target);
                return;
            }
            int written = copyAll(target, settings);
            System.out.println("[Fallout Gunpack] Gun pack ready in " + target + " (" + written + " files updated)");
        } catch (IOException | RuntimeException e) {
            System.err.println("[Fallout Gunpack] Could not export the gun pack to " + target + ": " + e);
        }
    }

    static String gunId(String file) {
        if (!file.startsWith(GUN_DATA) || !file.endsWith(GUN_DATA_END)) {
            return null;
        }
        return file.substring(GUN_DATA.length(), file.length() - GUN_DATA_END.length());
    }

    /** The recipe folder (gun, ammo, attachment) of a recipe file, or null for any other file. */
    static String recipeCategory(String file) {
        Matcher matcher = RECIPE.matcher(file);
        return matcher.matches() ? matcher.group(1) : null;
    }

    private static int copyAll(Path target, Settings settings) throws IOException {
        int changed = 0;
        for (String file : readIndex()) {
            Path dest = target.resolve(file);
            String category = recipeCategory(file);
            boolean leftOut = category != null && !settings.recipeEnabled(category)
                    || file.startsWith(ATTACHMENT_TAGS) && !settings.attachmentsEnabled();
            if (leftOut) {
                changed += Files.deleteIfExists(dest) ? 1 : 0;
            } else if (writeIfChanged(dest, content(file, settings))) {
                changed++;
            }
        }
        return changed;
    }

    private static byte[] content(String file, Settings settings) throws IOException {
        byte[] data = readBytes(file);
        String gun = gunId(file);
        double factor = gun == null ? 1 : settings.damageFactor(gun);
        if (factor == 1) {
            return data;
        }
        return GunDamage.scale(new String(data, StandardCharsets.UTF_8), factor).getBytes(StandardCharsets.UTF_8);
    }

    private static boolean writeIfChanged(Path dest, byte[] data) throws IOException {
        if (Files.exists(dest) && Arrays.equals(Files.readAllBytes(dest), data)) {
            return false;
        }
        Files.createDirectories(dest.getParent());
        Files.write(dest, data);
        return true;
    }

    /** Removes the pack's own folder and nothing else. */
    private static void deleteFolder(Path folder) throws IOException {
        if (!Files.isDirectory(folder) || !folder.getFileName().toString().equals(PACK_NAME)) {
            return;
        }
        List<Path> paths;
        try (Stream<Path> walk = Files.walk(folder)) {
            paths = new ArrayList<>(walk.sorted(Comparator.reverseOrder()).toList());
        }
        for (Path path : paths) {
            Files.delete(path);
        }
    }

    private static List<String> readIndex() throws IOException {
        List<String> files = new ArrayList<>();
        try (InputStream in = open(PACK_NAME + ".index");
             BufferedReader reader = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8))) {
            String line;
            while ((line = reader.readLine()) != null) {
                if (!line.isBlank() && !line.contains("..")) {
                    files.add(line.trim());
                }
            }
        }
        return files;
    }

    private static byte[] readBytes(String file) throws IOException {
        try (InputStream in = open(PACK_NAME + "/" + file)) {
            return in.readAllBytes();
        }
    }

    private static String readText(String file) throws IOException {
        return new String(readBytes(file), StandardCharsets.UTF_8);
    }

    private static InputStream open(String name) throws IOException {
        InputStream in = PackExporter.class.getResourceAsStream(JAR_ROOT + name);
        if (in == null) {
            throw new IOException("missing in jar: " + JAR_ROOT + name);
        }
        return in;
    }
}
