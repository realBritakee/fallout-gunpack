package me.xjqsh;

import java.util.ArrayList;
import java.util.List;

import com.tacz.guns.api.item.builder.AmmoItemBuilder;
import com.tacz.guns.api.item.builder.AttachmentItemBuilder;
import com.tacz.guns.api.item.builder.GunItemBuilder;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * The creative tab "Fallout Gunpack" for Minecraft 26.3 on NeoForge: all Fallout guns, ammo and the scope in one
 * place. The items also stay in TaCZ's own tabs. Written against Minecraft 26.3 (Identifier, CreativeModeTab).
 */
final class FalloutTab {
    static final String TITLE_KEY = "itemGroup.tab." + Fallout.MOD_ID;
    private static final String TAB_ID = "fallout_gunpack";
    private static final String ICON_GUN = "assault_rifle";

    private FalloutTab() {
    }

    static void register(IEventBus bus, Settings settings) {
        if (!settings.creativeTabEnabled() || !settings.packEnabled()) {
            return;
        }
        try {
            bus.addListener(RegisterEvent.class, FalloutTab::onRegister);
        } catch (RuntimeException | LinkageError e) {
            System.err.println("[Fallout Gunpack] Could not add the creative tab: " + e);
        }
    }

    private static void onRegister(RegisterEvent event) {
        if (!Registries.CREATIVE_MODE_TAB.equals(event.getRegistryKey())) {
            return;
        }
        try {
            event.register(Registries.CREATIVE_MODE_TAB, id(TAB_ID), FalloutTab::build);
        } catch (RuntimeException | LinkageError e) {
            System.err.println("[Fallout Gunpack] Could not register the creative tab: " + e);
        }
    }

    private static CreativeModeTab build() {
        return CreativeModeTab.builder()
                .title(Component.translatable(TITLE_KEY))
                .icon(() -> GunItemBuilder.create().setId(id(ICON_GUN)).build())
                .displayItems((parameters, output) -> items().forEach(output::accept))
                .build();
    }

    private static List<ItemStack> items() {
        List<ItemStack> items = new ArrayList<>();
        PackExporter.itemIds("guns").forEach(gun -> items.add(GunItemBuilder.create().setId(id(gun)).build()));
        PackExporter.itemIds("ammo").forEach(ammo -> items.add(AmmoItemBuilder.create().setId(id(ammo)).build()));
        PackExporter.itemIds("attachments")
                .forEach(part -> items.add(AttachmentItemBuilder.create().setId(id(part)).build()));
        return items;
    }

    private static Identifier id(String path) {
        return Identifier.fromNamespaceAndPath(Fallout.MOD_ID, path);
    }
}
