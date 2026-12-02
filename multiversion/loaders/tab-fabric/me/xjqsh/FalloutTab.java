package me.xjqsh;

import net.minecraft.class_1761;
import net.minecraft.class_2378;
import net.minecraft.class_2561;
import net.minecraft.class_7923;

/**
 * The creative tab "Fallout Gunpack" for Fabric 1.20.1 and 1.21.1 (TaCZ Reforged has no pack filter there):
 * all Fallout guns, ammo and the scope in one place. The items also stay in TaCZ's own tabs.
 * Registered the way TaCZ registers its own tabs. Intermediary names (read from the TaCZ Fabric jars):
 * class_1761 CreativeModeTab, class_2378.method_10230 Registry.register, class_7923.field_44687 the tab registry,
 * method_47321 title, method_47320 icon, method_47317 displayItems, method_47324 build,
 * class_2561.method_43471 Component.translatable, method_45423 Output.acceptAll.
 */
final class FalloutTab {
    private FalloutTab() {
    }

    static void register(Settings settings) {
        if (!settings.creativeTabEnabled() || !settings.packEnabled()) {
            return;
        }
        try {
            class_2378.method_10230(class_7923.field_44687, TabEra.id(TabItems.TAB_ID), build());
        } catch (RuntimeException | LinkageError e) {
            System.err.println("[Fallout Gunpack] Could not register the creative tab: " + e);
        }
    }

    private static class_1761 build() {
        return TabEra.builder()
                .method_47321(class_2561.method_43471(TabItems.TITLE_KEY))
                .method_47320(TabItems::icon)
                .method_47317((parameters, output) -> output.method_45423(TabItems.items()))
                .method_47324();
    }
}
