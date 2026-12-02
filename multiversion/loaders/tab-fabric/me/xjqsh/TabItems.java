package me.xjqsh;

import java.util.ArrayList;
import java.util.List;

import com.tacz.guns.api.item.builder.AmmoItemBuilder;
import com.tacz.guns.api.item.builder.AttachmentItemBuilder;
import net.minecraft.class_1799;

/**
 * What the creative tab shows on Fabric 1.20.1 and 1.21.1: every Fallout gun, ammo and the scope.
 * Fabric runs Minecraft under its intermediary names: class_1799 is ItemStack.
 */
final class TabItems {
    static final String TITLE_KEY = "itemGroup.tab." + Fallout.MOD_ID;
    static final String TAB_ID = "fallout_gunpack";
    private static final String ICON_GUN = "assault_rifle";

    private TabItems() {
    }

    static class_1799 icon() {
        return TabEra.gun(ICON_GUN);
    }

    static List<class_1799> items() {
        List<class_1799> items = new ArrayList<>();
        PackExporter.itemIds("guns").forEach(gun -> items.add(TabEra.gun(gun)));
        PackExporter.itemIds("ammo")
                .forEach(ammo -> items.add(AmmoItemBuilder.create().setId(TabEra.id(ammo)).build()));
        PackExporter.itemIds("attachments")
                .forEach(part -> items.add(AttachmentItemBuilder.create().setId(TabEra.id(part)).build()));
        return items;
    }
}
