package net.neoforged.neoforge.common;

import java.util.function.BooleanSupplier;
import java.util.function.DoubleSupplier;
import java.util.function.Predicate;
import java.util.function.Supplier;

import net.neoforged.fml.config.IConfigSpec;

/**
 * Compile-only stub of NeoForge's ModConfigSpec, with only the members the mod uses.
 * Signatures copied from javap of NeoForge 21.1.268 (1.21.1) and 26.3.0.118 (26.3), identical in both.
 * Never packaged; the real class comes from NeoForge at runtime.
 */
public class ModConfigSpec implements IConfigSpec {
    public static class Builder {
        public Builder comment(String comment) {
            throw new UnsupportedOperationException("stub");
        }

        public Builder translation(String key) {
            throw new UnsupportedOperationException("stub");
        }

        public Builder push(String path) {
            throw new UnsupportedOperationException("stub");
        }

        public Builder pop() {
            throw new UnsupportedOperationException("stub");
        }

        public BooleanValue define(String path, boolean defaultValue) {
            throw new UnsupportedOperationException("stub");
        }

        public <T> ConfigValue<T> define(String path, T defaultValue, Predicate<Object> validator) {
            throw new UnsupportedOperationException("stub");
        }

        public DoubleValue defineInRange(String path, double defaultValue, double min, double max) {
            throw new UnsupportedOperationException("stub");
        }

        public ModConfigSpec build() {
            throw new UnsupportedOperationException("stub");
        }
    }

    public static class ConfigValue<T> implements Supplier<T> {
        @Override
        public T get() {
            throw new UnsupportedOperationException("stub");
        }
    }

    public static class BooleanValue extends ConfigValue<Boolean> implements BooleanSupplier {
        @Override
        public boolean getAsBoolean() {
            throw new UnsupportedOperationException("stub");
        }
    }

    public static class DoubleValue extends ConfigValue<Double> implements DoubleSupplier {
        @Override
        public double getAsDouble() {
            throw new UnsupportedOperationException("stub");
        }
    }
}
