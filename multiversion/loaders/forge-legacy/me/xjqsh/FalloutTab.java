package me.xjqsh;

/**
 * The creative tab "Fallout Gunpack" for Forge 1.18.2 and 1.19.2: all Fallout guns, ammo and the scope in one place.
 * The items also stay in TaCZ's own tabs. These versions register a tab by creating it, as TaCZ does.
 */
final class FalloutTab {
    private FalloutTab() {
    }

    static void register(Settings settings) {
        if (!settings.creativeTabEnabled() || !settings.packEnabled()) {
            return;
        }
        try {
            new FalloutTabGroup();
        } catch (RuntimeException | LinkageError e) {
            System.err.println("[Fallout Gunpack] Could not create the creative tab: " + e);
        }
    }
}
