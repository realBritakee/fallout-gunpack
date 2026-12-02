package me.xjqsh;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Test-only entry for multiversion/test_build.py; never compiled into a jar.
 * keys GUN...                 print every translation key the settings use (with .tooltip)
 * base FILE                   print the close-range damage of a gun file
 * scale FILE FACTOR OUT       write the gun file with its bullet damage scaled
 * export GAME_DIR             run the Forge/Fabric start: settings file, then the pack (jar on the classpath)
 */
public final class SettingsTool {
    private SettingsTool() {
    }

    public static void main(String[] args) throws Exception {
        switch (args[0]) {
            case "keys":
                printKeys(args);
                break;
            case "base":
                System.out.println(GunDamage.closeRangeDamage(read(args[1])));
                break;
            case "scale":
                String scaled = GunDamage.scale(read(args[1]), Double.parseDouble(args[2]));
                Files.writeString(Paths.get(args[3]), scaled, StandardCharsets.UTF_8);
                break;
            case "ammo":
                System.out.println(PackExporter.ammoAmount(args[1]));
                break;
            case "ids":
                PackExporter.itemIds(args[1]).forEach(System.out::println);
                break;
            case "export":
                PackExporter.exportWithConfigFile(Paths.get(args[1]));
                break;
            default:
                System.err.println("unknown command " + args[0]);
                System.exit(2);
        }
    }

    private static void printKeys(String[] args) {
        Map<String, Double> guns = new LinkedHashMap<>();
        for (int i = 1; i < args.length; i++) {
            guns.put(args[i], 1.0);
        }
        Settings settings = new Settings(guns);
        for (Settings.Section section : settings.sections()) {
            System.out.println(section.translationKey());
            System.out.println(section.translationKey() + ".tooltip");
        }
        for (Settings.Option option : settings.options()) {
            System.out.println(option.translationKey());
            System.out.println(option.translationKey() + ".tooltip");
        }
    }

    private static String read(String file) throws Exception {
        return Files.readString(Path.of(file), StandardCharsets.UTF_8);
    }
}
