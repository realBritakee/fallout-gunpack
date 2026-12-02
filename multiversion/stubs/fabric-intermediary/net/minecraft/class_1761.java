package net.minecraft;

import java.util.Collection;
import java.util.function.Supplier;

/**
 * Compile-only stub of CreativeModeTab, Fabric intermediary names (1.20.1 and 1.21.1, read from the TaCZ Fabric jars):
 * class_7913 Builder (method_47321 title, method_47320 icon, method_47317 displayItems, method_47324 build),
 * class_7915 Row, class_7914 DisplayItemsGenerator, class_8128 ItemDisplayParameters, class_7704 Output.
 */
public class class_1761 {
    public static class_7913 method_47307(class_7915 row, int column) {
        throw new UnsupportedOperationException("stub");
    }

    public static class class_7913 {
        public class_7913 method_47321(class_2561 title) {
            throw new UnsupportedOperationException("stub");
        }

        public class_7913 method_47320(Supplier<class_1799> icon) {
            throw new UnsupportedOperationException("stub");
        }

        public class_7913 method_47317(class_7914 generator) {
            throw new UnsupportedOperationException("stub");
        }

        public class_1761 method_47324() {
            throw new UnsupportedOperationException("stub");
        }
    }

    public enum class_7915 {
        field_41049, field_41050
    }

    public interface class_7914 {
        void accept(class_8128 parameters, class_7704 output);
    }

    public static final class class_8128 {
    }

    public interface class_7704 {
        void method_45423(Collection<class_1799> stacks);
    }
}
