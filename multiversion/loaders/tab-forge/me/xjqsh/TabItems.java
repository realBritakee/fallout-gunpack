package me.xjqsh;

import java.util.ArrayList;
import java.util.List;

import com.tacz.guns.api.item.builder.AmmoItemBuilder;
import com.tacz.guns.api.item.builder.AttachmentItemBuilder;
import com.tacz.guns.api.item.builder.GunItemBuilder;
import com.tacz.guns.api.item.gun.FireMode;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;

/** What the creative tab shows on Forge 1.18.2 to 1.20.1: every Fallout gun, ammo and the scope. */
final class TabItems {
    /** The tab's language key is "itemGroup." + this label (old Forge builds it from the label itself). */
    static final String TAB_LABEL = "tab." + Fallout.MOD_ID;
    static final String TITLE_KEY = "itemGroup." + TAB_LABEL;
    static final String TAB_ID = "fallout_gunpack";
    private static final String ICON_GUN = "assault_rifle";

    private TabItems() {
    }

    static ItemStack icon() {
        return gun(ICON_GUN);
    }

    static List<ItemStack> items() {
        List<ItemStack> items = new ArrayList<>();
        PackExporter.itemIds("guns").forEach(gun -> items.add(gun(gun)));
        PackExporter.itemIds("ammo").forEach(ammo -> items.add(AmmoItemBuilder.create().setId(id(ammo)).build()));
        PackExporter.itemIds("attachments")
                .forEach(part -> items.add(AttachmentItemBuilder.create().setId(id(part)).build()));
        return items;
    }

    /** A gun that comes loaded, as in TaCZ's own tabs (a one-shot gun like a rocket launcher cannot be reloaded). */
    static ItemStack gun(String path) {
        return GunItemBuilder.create().setId(id(path)).setFireMode(FireMode.valueOf(PackExporter.fireMode(path)))
                .setAmmoCount(PackExporter.ammoAmount(path)).setAmmoInBarrel(true).build();
    }

    static ResourceLocation id(String path) {
        return new ResourceLocation(Fallout.MOD_ID, path);
    }
}
