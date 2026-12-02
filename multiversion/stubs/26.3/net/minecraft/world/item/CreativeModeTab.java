package net.minecraft.world.item;

import java.util.function.Supplier;

import net.minecraft.network.chat.Component;

/** Compile-only stub of Minecraft 26.3's CreativeModeTab, signatures read from NeoForge 26.3.0.118. Never packaged. */
public class CreativeModeTab {
    public static Builder builder() {
        throw new UnsupportedOperationException("stub");
    }

    public static Builder builder(Row row, int column) {
        throw new UnsupportedOperationException("stub");
    }

    public enum Row {
        TOP, BOTTOM
    }

    public static class Builder {
        public Builder title(Component title) {
            throw new UnsupportedOperationException("stub");
        }

        public Builder icon(Supplier<ItemStack> icon) {
            throw new UnsupportedOperationException("stub");
        }

        public Builder displayItems(DisplayItemsGenerator generator) {
            throw new UnsupportedOperationException("stub");
        }

        public CreativeModeTab build() {
            throw new UnsupportedOperationException("stub");
        }
    }

    public interface DisplayItemsGenerator {
        void accept(ItemDisplayParameters parameters, Output output);
    }

    public static final class ItemDisplayParameters {
    }

    public interface Output {
        void accept(ItemStack stack);
    }
}
