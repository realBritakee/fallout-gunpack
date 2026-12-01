package me.xjqsh;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Copies the gun pack from inside this jar into the game's "tacz" folder, where every TaCZ version
 * (original 1.1.4, 1.1.8, 1.2.0 and Reforged) scans for gun packs.
 * TaCZ's own export API cannot read resources of other mods on newer loaders, so the mod does it itself.
 * The build writes an index file that lists every file of the pack.
 */
public final class PackExporter {
    static final String JAR_ROOT = "/assets/tacz_fallout/custom/";
    static final String PACK_NAME = "fallout_gunpack";

    private PackExporter() {
    }

    public static void export() {
        Path target = Paths.get("tacz", PACK_NAME).toAbsolutePath();
        try {
            int written = copyAll(target);
            System.out.println("[Fallout Gunpack] Gun pack ready in " + target + " (" + written + " files updated)");
        } catch (IOException | RuntimeException e) {
            System.err.println("[Fallout Gunpack] Could not export the gun pack to " + target + ": " + e);
        }
    }

    private static int copyAll(Path target) throws IOException {
        int written = 0;
        for (String file : readIndex()) {
            if (copyIfChanged(file, target.resolve(file))) {
                written++;
            }
        }
        return written;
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

    private static boolean copyIfChanged(String file, Path dest) throws IOException {
        byte[] data;
        try (InputStream in = open(PACK_NAME + "/" + file)) {
            data = in.readAllBytes();
        }
        if (Files.exists(dest) && Arrays.equals(Files.readAllBytes(dest), data)) {
            return false;
        }
        Files.createDirectories(dest.getParent());
        Files.write(dest, data);
        return true;
    }

    private static InputStream open(String name) throws IOException {
        InputStream in = PackExporter.class.getResourceAsStream(JAR_ROOT + name);
        if (in == null) {
            throw new IOException("missing in jar: " + JAR_ROOT + name);
        }
        return in;
    }
}
