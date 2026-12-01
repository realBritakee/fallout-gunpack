package me.xjqsh;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.DoubleSupplier;

import net.neoforged.fml.ModContainer;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.common.ModConfigSpec;

/**
 * Registers the settings as a NeoForge startup config (config/tacz_fallout-startup.toml).
 * Startup configs are read the moment they are registered, before the pack is copied, and any mod that lists
 * NeoForge configs (Dungeon Config, also inside Almanac) shows them; changes apply at the next start.
 */
final class NeoForgeSettings {
    private NeoForgeSettings() {
    }

    static Settings register(ModContainer container, Settings settings) {
        try {
            Map<String, DoubleSupplier> values = new LinkedHashMap<>();
            container.registerConfig(ModConfig.Type.STARTUP, build(settings, values));
            values.forEach((path, value) -> settings.set(path, value.getAsDouble()));
        } catch (RuntimeException | LinkageError e) {
            System.err.println("[Fallout Gunpack] Could not register the settings with NeoForge, using defaults: " + e);
        }
        return settings;
    }

    private static ModConfigSpec build(Settings settings, Map<String, DoubleSupplier> values) {
        ModConfigSpec.Builder builder = new ModConfigSpec.Builder();
        for (Settings.Section section : settings.sections()) {
            builder.comment(section.comment()).translation(section.translationKey()).push(section.name());
            for (Settings.Option option : settings.options()) {
                if (option.section() == section) {
                    values.put(option.path(), define(builder, option));
                }
            }
            builder.pop();
        }
        return builder.build();
    }

    private static DoubleSupplier define(ModConfigSpec.Builder builder, Settings.Option option) {
        String range = option.flag() ? "" : " Range: " + option.min() + " ~ " + option.max();
        builder.comment(option.comment() + range).translation(option.translationKey());
        if (option.flag()) {
            ModConfigSpec.BooleanValue value = builder.define(option.key(), option.def() != 0);
            return () -> value.getAsBoolean() ? 1 : 0;
        }
        // Defined without a NeoForge range on purpose: Dungeon Config shows a ranged number as a slider and an
        // unranged one as a text box, where players can type an exact value. The validator keeps the range
        // (an invalid value goes back to its default) and accepts whole numbers typed into the file.
        ModConfigSpec.ConfigValue<Object> value = builder.define(option.key(), (Object) option.def(),
                raw -> inRange(raw, option));
        return () -> ((Number) value.get()).doubleValue();
    }

    private static boolean inRange(Object raw, Settings.Option option) {
        if (!(raw instanceof Number number)) {
            return false;
        }
        double value = number.doubleValue();
        return value >= option.min() && value <= option.max();
    }
}
