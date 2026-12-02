package net.minecraft.world.item;

import net.minecraft.core.NonNullList;

/**
 * Compile-only stub of CreativeModeTab as in Forge 1.18.2 and 1.19.2 (a class every tab extends), with the
 * SRG names TaCZ overrides: m_6976_ is makeIcon, m_6151_ is fillItemList. Never packaged.
 */
public abstract class CreativeModeTab {
    public CreativeModeTab(String label) {
    }

    public abstract ItemStack m_6976_();

    public void m_6151_(NonNullList<ItemStack> items) {
    }
}
