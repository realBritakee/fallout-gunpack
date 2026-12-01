package me.xjqsh;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

/**
 * Reads and writes the settings file on loaders without NeoForge's config system (Forge, Fabric, Quilt).
 * Same file name, sections and keys as the NeoForge startup config, in the simple TOML form it uses:
 * [section], key = value and # comments. Missing or invalid values fall back to their defaults, and the
 * file is written back with every option, so new options appear without breaking an old file.
 */
public final class PlainConfig {
    private PlainConfig() {
    }

    public static Settings load(Path file, Settings settings) {
        try {
            if (Files.exists(file)) {
                read(Files.readAllLines(file, StandardCharsets.UTF_8), settings);
            }
            String text = write(settings);
            if (!Files.exists(file) || !Files.readString(file, StandardCharsets.UTF_8).equals(text)) {
                Files.createDirectories(file.toAbsolutePath().getParent());
                Files.writeString(file, text, StandardCharsets.UTF_8);
            }
        } catch (IOException | RuntimeException e) {
            System.err.println("[Fallout Gunpack] Could not read or write " + file + ", using defaults: " + e);
        }
        return settings;
    }

    static void read(List<String> lines, Settings settings) {
        String section = "";
        for (String raw : lines) {
            String line = raw.trim();
            if (line.isEmpty() || line.startsWith("#")) {
                continue;
            }
            if (line.startsWith("[") && line.endsWith("]")) {
                section = line.substring(1, line.length() - 1).trim();
                continue;
            }
            int equals = line.indexOf('=');
            if (equals > 0) {
                readValue(section + "." + line.substring(0, equals).trim(), line.substring(equals + 1).trim(),
                        settings);
            }
        }
    }

    private static void readValue(String path, String text, Settings settings) {
        Settings.Option option = settings.option(path);
        if (option == null) {
            return;
        }
        Double value = option.flag() ? parseFlag(text) : parseNumber(text);
        if (value == null) {
            System.err.println("[Fallout Gunpack] Setting " + path + " = " + text + " is not valid, using "
                    + show(option, option.def()));
            return;
        }
        settings.set(path, value);
    }

    private static Double parseFlag(String text) {
        if (text.equals("true")) {
            return 1.0;
        }
        return text.equals("false") ? 0.0 : null;
    }

    private static Double parseNumber(String text) {
        try {
            return Double.parseDouble(text);
        } catch (NumberFormatException e) {
            return null;
        }
    }

    static String write(Settings settings) {
        StringBuilder out = new StringBuilder();
        for (Settings.Section section : settings.sections()) {
            out.append("#").append(section.comment()).append("\n[").append(section.name()).append("]\n");
            for (Settings.Option option : settings.options()) {
                if (option.section() == section) {
                    writeOption(out, option, settings.value(option.path()));
                }
            }
            out.append("\n");
        }
        return out.toString();
    }

    private static void writeOption(StringBuilder out, Settings.Option option, double value) {
        out.append("\t#").append(option.comment()).append("\n");
        if (!option.flag()) {
            out.append("\t#Range: ").append(show(option, option.min())).append(" ~ ")
                    .append(show(option, option.max())).append("\n");
        }
        out.append("\t#Default: ").append(show(option, option.def())).append("\n");
        out.append("\t").append(option.key()).append(" = ").append(show(option, value)).append("\n");
    }

    private static String show(Settings.Option option, double value) {
        if (option.flag()) {
            return value != 0 ? "true" : "false";
        }
        return Double.toString(value);
    }
}
