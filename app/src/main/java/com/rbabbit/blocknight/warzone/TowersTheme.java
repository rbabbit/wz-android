package com.rbabbit.blocknight.warzone;

/** Shared war-table materials; original game artwork retains its own colours. */
final class TowersTheme {
    static final int BACKGROUND = 0xFFE5CDA2;
    static final int PANEL = 0xFFEAD6B2;
    static final int CONTROL = 0xFFE3C99C;
    static final int CARD_SELECTED = 0xFFE9BC72;
    static final int PRIMARY = 0xFFE9A031;
    static final int TEXT = 0xFF241F16;
    static final int SECONDARY = 0xFF62513B;
    static final int DISABLED = 0xFF8B795D;
    static final int ON_PRIMARY = 0xFF241F16;
    static final int RIPPLE = 0x22241F16;
    static final int PRIMARY_RIPPLE = 0x22101010;

    static android.content.res.ColorStateList buttonText(boolean primary) {
        return controlText(primary, TEXT);
    }

    static android.content.res.ColorStateList controlText(boolean primary, int normalInk) {
        return new android.content.res.ColorStateList(new int[][] {
                new int[] {-android.R.attr.state_enabled},
                new int[] {android.R.attr.state_pressed},
                new int[] {android.R.attr.state_selected},
                new int[] {android.R.attr.state_checked},
                new int[] { }
        }, new int[] {primary ? 0xFF77664E : DISABLED, TEXT, ON_PRIMARY, ON_PRIMARY,
                primary ? ON_PRIMARY : normalInk});
    }

    static android.graphics.drawable.Drawable control(android.content.Context context, int fill, int radiusDp) {
        return new TowersControlDrawable(context, fill, radiusDp);
    }

    private TowersTheme() { }
}
