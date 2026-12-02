package net.minecraft.world.item;

import java.util.Collection;
import java.util.function.Supplier;

import net.minecraft.network.chat.Component;

/**
 * Compile-only stub of CreativeModeTab for Forge 1.20.1, SRG names read from the TaCZ Forge jar:
 * Builder m_257941_ title, m_257737_ icon, m_257501_ displayItems, m_257652_ build;
 * DisplayItemsGenerator.m_257865_; Output.m_246601_ is acceptAll. Never packaged.
 */
public class CreativeModeTab {
    public static Builder builder() {
        throw new UnsupportedOperationException("stub");
    }

    public static class Builder {
        public Builder m_257941_(Component title) {
            throw new UnsupportedOperationException("stub");
        }

        public Builder m_257737_(Supplier<ItemStack> icon) {
            throw new UnsupportedOperationException("stub");
        }

        public Builder m_257501_(DisplayItemsGenerator generator) {
            throw new UnsupportedOperationException("stub");
        }

        public CreativeModeTab m_257652_() {
            throw new UnsupportedOperationException("stub");
        }
    }

    public interface DisplayItemsGenerator {
        void m_257865_(ItemDisplayParameters parameters, Output output);
    }

    public static final class ItemDisplayParameters {
    }

    public interface Output {
        void m_246601_(Collection<ItemStack> stacks);
    }
}
