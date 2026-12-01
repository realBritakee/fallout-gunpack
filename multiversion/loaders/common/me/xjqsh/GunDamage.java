package me.xjqsh;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

/**
 * Reads and changes the damage values of a TaCZ gun data file without a JSON library.
 * Gun files are lenient JSON with comments, so the text is split into tokens that skip comments,
 * and only the numbers are replaced: comments and layout stay as they are.
 * Every "damage" inside the "bullet" section counts (base damage, distance table, explosion); melee does not.
 */
public final class GunDamage {
    private static final Pattern NUMBER = Pattern.compile("-?\\d+(\\.\\d+)?([eE][+-]?\\d+)?");
    private static final String PUNCTUATION = "{}[]:,";

    /** kind: '"' for a string (start/end without quotes), 'v' for a bare value, else the punctuation character. */
    private record Token(char kind, int start, int end) {
    }

    /** A damage number inside the bullet section; depth 0 is the bullet's own base damage. */
    private record Entry(int start, int end, int depth) {
    }

    private GunDamage() {
    }

    /**
     * The damage TaCZ shows in the gun tooltip: the first (closest) entry of the distance table,
     * or the bullet's base damage when the gun has no table; -1 if the file has neither.
     */
    public static double closeRangeDamage(String text) {
        double base = -1;
        for (Entry entry : bulletDamage(text)) {
            double value = Double.parseDouble(text.substring(entry.start(), entry.end()));
            if (entry.depth() >= 2) {
                return value;
            }
            if (entry.depth() == 0 && base < 0) {
                base = value;
            }
        }
        return base;
    }

    /** The file with every bullet damage multiplied by the factor, rounded to two decimals. */
    public static String scale(String text, double factor) {
        StringBuilder out = new StringBuilder(text);
        List<Entry> entries = bulletDamage(text);
        for (int i = entries.size() - 1; i >= 0; i--) {
            Entry entry = entries.get(i);
            double value = Double.parseDouble(text.substring(entry.start(), entry.end()));
            out.replace(entry.start(), entry.end(), format(value * factor));
        }
        return out.toString();
    }

    static String format(double value) {
        return BigDecimal.valueOf(value).setScale(2, RoundingMode.HALF_UP).stripTrailingZeros().toPlainString();
    }

    private static List<Entry> bulletDamage(String text) {
        List<Token> tokens = tokens(text);
        int depth = 0;
        for (int i = 0; i < tokens.size(); i++) {
            char kind = tokens.get(i).kind();
            if (kind == '{' || kind == '[') {
                depth++;
            } else if (kind == '}' || kind == ']') {
                depth--;
            } else if (depth == 1 && isKey(text, tokens, i, "bullet") && kindAt(tokens, i + 2) == '{') {
                return damageIn(text, tokens, i + 2);
            }
        }
        return List.of();
    }

    private static List<Entry> damageIn(String text, List<Token> tokens, int open) {
        List<Entry> entries = new ArrayList<>();
        int depth = 0;
        for (int i = open + 1; i < tokens.size(); i++) {
            char kind = tokens.get(i).kind();
            if (kind == '{' || kind == '[') {
                depth++;
            } else if (kind == '}' || kind == ']') {
                if (depth == 0) {
                    break;
                }
                depth--;
            } else if (isKey(text, tokens, i, "damage") && kindAt(tokens, i + 2) == 'v') {
                Token value = tokens.get(i + 2);
                if (NUMBER.matcher(text.substring(value.start(), value.end())).matches()) {
                    entries.add(new Entry(value.start(), value.end(), depth));
                }
            }
        }
        return entries;
    }

    private static boolean isKey(String text, List<Token> tokens, int i, String name) {
        Token token = tokens.get(i);
        return token.kind() == '"' && kindAt(tokens, i + 1) == ':'
                && text.substring(token.start(), token.end()).equals(name);
    }

    private static char kindAt(List<Token> tokens, int i) {
        return i < tokens.size() ? tokens.get(i).kind() : 0;
    }

    private static List<Token> tokens(String text) {
        List<Token> tokens = new ArrayList<>();
        int i = 0;
        while (i < text.length()) {
            char c = text.charAt(i);
            if (Character.isWhitespace(c)) {
                i++;
            } else if (text.startsWith("//", i)) {
                int end = text.indexOf('\n', i);
                i = end < 0 ? text.length() : end;
            } else if (text.startsWith("/*", i)) {
                int end = text.indexOf("*/", i + 2);
                i = end < 0 ? text.length() : end + 2;
            } else if (c == '"') {
                int end = stringEnd(text, i + 1);
                tokens.add(new Token('"', i + 1, end));
                i = end + 1;
            } else if (PUNCTUATION.indexOf(c) >= 0) {
                tokens.add(new Token(c, i, i + 1));
                i++;
            } else {
                int end = valueEnd(text, i);
                tokens.add(new Token('v', i, end));
                i = end;
            }
        }
        return tokens;
    }

    private static int stringEnd(String text, int i) {
        while (i < text.length() && text.charAt(i) != '"') {
            i += text.charAt(i) == '\\' ? 2 : 1;
        }
        return Math.min(i, text.length());
    }

    private static int valueEnd(String text, int start) {
        int i = start;
        while (i < text.length()) {
            char c = text.charAt(i);
            if (Character.isWhitespace(c) || PUNCTUATION.indexOf(c) >= 0 || c == '"' || c == '/') {
                break;
            }
            i++;
        }
        return Math.max(i, start + 1);
    }
}
