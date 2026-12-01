package me.xjqsh;

import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * The Fallout Gunpack settings: names, comments, defaults and ranges, the same for every loader.
 * NeoForge shows them as a startup config (and so in Dungeon Config); Forge and Fabric read the same file
 * through {@link PlainConfig}. Every value is a number; an on/off setting is 1 or 0.
 * Menu names come from the language files: {@code tacz_fallout.configuration.<section>.<key>} and its
 * {@code .tooltip}; the comments here are what the config file shows.
 */
public final class Settings {
    /** The name NeoForge gives a startup config of this mod; Forge and Fabric use the same file. */
    public static final String FILE_NAME = "tacz_fallout-startup.toml";
    public static final String LANG_PREFIX = "tacz_fallout.configuration.";

    public static final String ENABLED = "general.enabled";
    public static final String ATTACHMENTS = "general.attachments";
    public static final String CREATIVE_TAB = "general.creative_tab";
    public static final String GUN_RECIPES = "recipes.guns";
    public static final String AMMO_RECIPES = "recipes.ammo";
    public static final String SCOPE_RECIPES = "recipes.scope";
    public static final String MULTIPLIER = "damage.multiplier";
    static final double MAX_GUN_DAMAGE = 1000;
    static final double MAX_MULTIPLIER = 10;

    public record Section(String name, String comment) {
        public String translationKey() {
            return LANG_PREFIX + name;
        }
    }

    public record Option(Section section, String key, String comment, boolean flag, double def, double min,
                         double max) {
        public String path() {
            return section.name() + "." + key;
        }

        public String translationKey() {
            return LANG_PREFIX + path();
        }
    }

    public static final Section GENERAL = new Section("general",
            "Switch the whole gun pack on or off. Every change takes effect after a restart.");
    public static final Section RECIPES = new Section("recipes",
            "Which Fallout recipes the gun smith table offers.");
    public static final Section DAMAGE = new Section("damage",
            "Damage per shot of each Fallout gun, and one multiplier on top for all of them.");

    private final List<Option> options = new ArrayList<>();
    private final Map<String, Option> byPath = new LinkedHashMap<>();
    private final Map<String, Double> values = new LinkedHashMap<>();

    /** Settings at their defaults; gunDefaults maps each gun id to its close-range damage. */
    public Settings(Map<String, Double> gunDefaults) {
        add(flag(GENERAL, "enabled", "Load the Fallout gun pack. Off removes the pack from the tacz folder."));
        add(flag(GENERAL, "attachments",
                "Allow TaCZ attachments (sights, muzzles, magazines, stocks) on the Fallout guns."));
        add(flag(GENERAL, "creative_tab",
                "Show the Fallout Gunpack creative tab with all Fallout guns, ammo and the scope."));
        add(flag(RECIPES, "guns", "Recipes for the Fallout guns."));
        add(flag(RECIPES, "ammo", "Recipes for the Fallout ammo."));
        add(flag(RECIPES, "scope", "Recipe for the DZJ-08 scope."));
        add(new Option(DAMAGE, "multiplier", "Multiplies the damage of every Fallout gun.",
                false, 1, 0, MAX_MULTIPLIER));
        gunDefaults.forEach((gun, damage) -> add(new Option(DAMAGE, gun,
                "Close-range damage per shot of " + gun
                        + " (the value in the gun's tooltip). All other damage of the gun changes by the same share.",
                false, damage, 0, Math.max(MAX_GUN_DAMAGE, damage))));
    }

    private static Option flag(Section section, String key, String comment) {
        return new Option(section, key, comment, true, 1, 0, 1);
    }

    private void add(Option option) {
        options.add(option);
        byPath.put(option.path(), option);
        values.put(option.path(), option.def());
    }

    public List<Option> options() {
        return Collections.unmodifiableList(options);
    }

    public List<Section> sections() {
        return List.of(GENERAL, RECIPES, DAMAGE);
    }

    public Option option(String path) {
        return byPath.get(path);
    }

    /** Set a value, kept inside the option's range; returns false for an unknown path. */
    public boolean set(String path, double value) {
        Option option = byPath.get(path);
        if (option == null) {
            return false;
        }
        values.put(path, Math.max(option.min(), Math.min(option.max(), value)));
        return true;
    }

    public double value(String path) {
        return values.get(path);
    }

    public boolean on(String path) {
        return values.get(path) != 0;
    }

    public boolean packEnabled() {
        return on(ENABLED);
    }

    public boolean attachmentsEnabled() {
        return on(ATTACHMENTS);
    }

    public boolean creativeTabEnabled() {
        return on(CREATIVE_TAB);
    }

    /** Whether recipes of a recipe folder (gun, ammo, attachment) stay in the pack. */
    public boolean recipeEnabled(String category) {
        switch (category) {
            case "gun":
                return on(GUN_RECIPES);
            case "ammo":
                return on(AMMO_RECIPES);
            case "attachment":
                return on(SCOPE_RECIPES);
            default:
                return true;
        }
    }

    /** How much the damage of one gun changes: chosen damage / default damage, times the multiplier. */
    public double damageFactor(String gun) {
        double factor = value(MULTIPLIER);
        Option option = byPath.get(DAMAGE.name() + "." + gun);
        if (option != null && option.def() > 0) {
            factor *= value(option.path()) / option.def();
        }
        return factor;
    }
}
