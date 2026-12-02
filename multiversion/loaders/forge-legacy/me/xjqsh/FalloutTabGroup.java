package me.xjqsh;

import net.minecraft.core.NonNullList;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;

/**
 * The tab itself. Its title comes from the language key "itemGroup." + label. Forge runs Minecraft under SRG names
 * (read from the TaCZ jars): m_6976_ is makeIcon, m_6151_ is fillItemList.
 */
final class FalloutTabGroup extends CreativeModeTab {
    FalloutTabGroup() {
        super(TabItems.TAB_LABEL);
    }

    @Override
    public ItemStack m_6976_() {
        return TabItems.icon();
    }

    @Override
    public void m_6151_(NonNullList<ItemStack> list) {
        list.addAll(TabItems.items());
    }
}
