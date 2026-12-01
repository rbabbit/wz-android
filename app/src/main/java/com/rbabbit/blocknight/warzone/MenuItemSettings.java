package com.rbabbit.blocknight.warzone;
import android.content.Context;
/** Card/image size only;5 preserves the approved large two-by-two catalogue. */
final class MenuItemSettings {
    static int level(Context c) { return Math.max(1,Math.min(10,c.getSharedPreferences("in_game_ui",Context.MODE_PRIVATE).getInt("menu_item_size",5))); }
    static void setLevel(Context c,int value) { c.getSharedPreferences("in_game_ui",Context.MODE_PRIVATE).edit().putInt("menu_item_size",Math.max(1,Math.min(10,value))).apply(); }
    private MenuItemSettings() {}
}
