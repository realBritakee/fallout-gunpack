package me.xjqsh;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.DeferredRegister;

/**
 * The creative tab "Fallout Gunpack" for Forge 1.20.1: all Fallout guns, ammo and the scope in one place. The items
 * also stay in TaCZ's own tabs. Registered through a DeferredRegister, as TaCZ does. Forge runs Minecraft under SRG
 * names (read from the TaCZ Forge jar): Registries.f_279569_ the tab registry key, Component.m_237115_ translatable,
 * Builder m_257941_ title, m_257737_ icon, m_257501_ displayItems, m_257652_ build, Output.m_246601_ acceptAll.
 */
final class FalloutTab {
    private FalloutTab() {
    }

    static void register(Settings settings) {
        if (!settings.creativeTabEnabled() || !settings.packEnabled()) {
            return;
        }
        try {
            DeferredRegister<CreativeModeTab> tabs = DeferredRegister.create(Registries.f_279569_, Fallout.MOD_ID);
            tabs.register(TabItems.TAB_ID, FalloutTab::build);
            tabs.register(FMLJavaModLoadingContext.get().getModEventBus());
        } catch (RuntimeException | LinkageError e) {
            System.err.println("[Fallout Gunpack] Could not register the creative tab: " + e);
        }
    }

    private static CreativeModeTab build() {
        return CreativeModeTab.builder()
                .m_257941_(Component.m_237115_(TabItems.TITLE_KEY))
                .m_257737_(TabItems::icon)
                .m_257501_((parameters, output) -> output.m_246601_(TabItems.items()))
                .m_257652_();
    }
}
