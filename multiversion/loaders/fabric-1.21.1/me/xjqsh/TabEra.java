package me.xjqsh;

import com.tacz.guns.api.item.builder.GunItemBuilder;
import com.tacz.guns.api.item.gun.FireMode;
import com.tacz.guns.util.VanillaLookup;
import net.minecraft.class_1761;
import net.minecraft.class_1799;
import net.minecraft.class_2960;

/**
 * What differs between Fabric 1.21.1 and 1.20.1: how a resource id, a tab builder and a gun stack are made
 * (TaCZ's gun builder needs the registry access on 1.21.1).
 */
final class TabEra {
    private TabEra() {
    }

    static class_2960 id(String path) {
        return class_2960.method_60655(Fallout.MOD_ID, path);
    }

    /** Vanilla builder with a row and a column, as TaCZ Fabric 1.21.1 creates its tabs. */
    static class_1761.class_7913 builder() {
        return class_1761.method_47307(class_1761.class_7915.field_41049, 0);
    }

    static class_1799 gun(String path) {
        return GunItemBuilder.create().setId(id(path)).setFireMode(FireMode.valueOf(PackExporter.fireMode(path)))
                .setAmmoCount(PackExporter.ammoAmount(path)).setAmmoInBarrel(true).build(VanillaLookup.get());
    }
}
