package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.graphics.drawable.Drawable;
import android.text.SpannableString;
import android.text.Spanned;
import android.text.style.ImageSpan;
import android.view.Gravity;
import android.view.View;
import android.view.WindowInsets;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

final class QuickGameSetupView extends LinearLayout {
    interface Actions {
        void start(int level);
        void savedGames();
        void back();
    }

    private static final int COMPLETE = 0xFF4D612F;
    private final QuickTowersProgress progress;
    private final Typeface face;
    private final MapPreviewPager maps;
    private final TextView overall, mapName, mapProgress, position, access;
    private final TextView[] levels = new TextView[QuickTowersProgress.LEVELS_PER_MAP];
    private final Button previous, next, start;
    private String selectedMap;
    private int selectedLevel;

    QuickGameSetupView(Context context, QuickTowersProgress progress, Actions actions) {
        super(context);
        this.progress = progress;
        face = WarTable.face(context);
        setOrientation(VERTICAL);
        WarTable.install(this);
        setClickable(true);
        setFocusableInTouchMode(true);
        setPadding(dp(18), dp(8), dp(18), dp(12));

        LinearLayout header = new LinearLayout(context);
        header.setGravity(Gravity.CENTER_VERTICAL);
        Button back = button("BACK", false);
        back.setContentDescription("Back to Home");
        back.setOnClickListener(v -> actions.back());
        header.addView(back, new LayoutParams(dp(70), dp(48)));
        TextView title = text("QUICK GAME", 23, TowersTheme.TEXT);
        title.setTypeface(face);
        title.setPadding(dp(12), 0, dp(8), 0);
        header.addView(title, new LayoutParams(0, -2, 1));
        overall = text("", 13, COMPLETE);
        overall.setGravity(Gravity.END);
        overall.setAccessibilityLiveRegion(ACCESSIBILITY_LIVE_REGION_POLITE);
        header.addView(overall, new LayoutParams(-2, -2));
        addView(header, new LayoutParams(-1, -2));

        LinearLayout body = new LinearLayout(context);
        LayoutParams bodyParams = new LayoutParams(-1, 0, 1);
        bodyParams.topMargin = dp(8);
        addView(body, bodyParams);

        LinearLayout left = new LinearLayout(context);
        left.setOrientation(VERTICAL);
        body.addView(left, new LayoutParams(0, -1, 45));
        selectedMap = QuickTowersProgress.mapForLevel(progress.nextLevel());
        MapLevelCatalog catalog = MapLevelCatalog.get(context);
        List<MapLevelCatalog.Level> entries = new ArrayList<>();
        for (String map : QuickTowersProgress.MAPS) entries.add(catalog.level(map));
        maps = new MapPreviewPager(context, face, level -> {
            if (!level.id.equals(selectedMap)) selectedLevel = 0;
            selectedMap = level.id;
            refresh();
        });
        maps.setPreviewOnly(true);
        maps.showLevels(entries, selectedMap);
        left.addView(maps, new LayoutParams(-1, 0, 1));

        LinearLayout browse = new LinearLayout(context);
        browse.setGravity(Gravity.CENTER);
        previous = button("‹", false);
        previous.setContentDescription("Previous map");
        previous.setOnClickListener(v -> maps.browseBy(-1));
        next = button("›", false);
        next.setContentDescription("Next map");
        next.setOnClickListener(v -> maps.browseBy(1));
        position = text("", 13, TowersTheme.SECONDARY);
        position.setGravity(Gravity.CENTER);
        browse.addView(previous, new LayoutParams(dp(48), dp(46)));
        browse.addView(position, new LayoutParams(dp(80), -2));
        browse.addView(next, new LayoutParams(dp(48), dp(46)));
        left.addView(browse, new LayoutParams(-1, -2));

        LinearLayout right = new LinearLayout(context);
        right.setOrientation(VERTICAL);
        LayoutParams rightParams = new LayoutParams(0, -1, 55);
        rightParams.leftMargin = dp(16);
        body.addView(right, rightParams);
        ScrollView scroll = new ScrollView(context);
        scroll.setOverScrollMode(OVER_SCROLL_NEVER);
        LinearLayout details = new LinearLayout(context);
        details.setOrientation(VERTICAL);
        details.setPadding(0, dp(4), 0, dp(5));
        scroll.addView(details, new ScrollView.LayoutParams(-1, -2));
        right.addView(scroll, new LayoutParams(-1, 0, 1));
        mapName = text("", 24, TowersTheme.TEXT);
        mapName.setTypeface(face);
        details.addView(mapName);
        mapProgress = text("", 13, TowersTheme.SECONDARY);
        addWithGap(details, mapProgress, 6);
        TextView objective = text("Protect your Command Centre at all costs. Tap open ground to place defences. Survive every wave to unlock the next level.",
                14, TowersTheme.TEXT);
        addWithGap(details, objective, 8);

        for (int first = 0; first < levels.length; first += 5) {
            LinearLayout row = new LinearLayout(context);
            for (int i = first; i < first + 5; i++) {
                levels[i] = text("", 15, TowersTheme.TEXT);
                levels[i].setTypeface(face);
                levels[i].setGravity(Gravity.CENTER);
                final int offset = i;
                levels[i].setOnClickListener(v -> {
                    selectedLevel = QuickTowersProgress.firstLevel(selectedMap) + offset;
                    refresh();
                });
                LayoutParams cell = new LayoutParams(0, dp(48), 1);
                if (i > first) cell.leftMargin = dp(5);
                row.addView(levels[i], cell);
            }
            addWithGap(details, row, first == 0 ? 12 : 5);
        }
        access = text("", 13, TowersTheme.SECONDARY);
        addWithGap(details, access, 10);
        start = button("", true);
        start.setOnClickListener(v -> {
            maps.settleSelection();
            int level = levelToPlay();
            if (level > 0) actions.start(level);
        });
        right.addView(start, new LayoutParams(-1, dp(48)));

        setOnApplyWindowInsetsListener((view, insets) -> {
            if (android.os.Build.VERSION.SDK_INT >= 30) {
                android.graphics.Insets safe = insets.getInsets(
                        WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                setPadding(0,0,0,0);
            }
            return insets;
        });
        WarTableScene scene=new WarTableScene(context);scene.chrome("QUICK GAME",back);
        scene.text(mapName,22,true);scene.text(overall,12,false);scene.text(mapProgress,13,false);scene.text(objective,14,false);scene.text(access,12,false);
        mapName.setGravity(Gravity.START);mapName.setBackground(null);overall.setGravity(Gravity.START);
        LinearLayout previewColumn=scene.column(mapName,overall);scene.fill(previewColumn,maps);scene.add(previewColumn,scene.pager(previous,position,next),48);
        LinearLayout levelChoices=(LinearLayout)scene.unscroll(scroll);
        for(TextView level:levels){level.setTextSize(15);level.setPadding(0,0,0,0);}
        LinearLayout information=scene.column(mapProgress,levelChoices,objective,access);
        scene.page(scene.split(scene.panel(previewColumn,null),scene.panel(scene.scroll(information),null)));
        Button saves=button("SAVED GAMES",false);saves.setOnClickListener(v -> actions.savedGames());
        scene.footerActions(saves,start);
        setPadding(0,0,0,0);removeAllViews();addView(scene,new LayoutParams(-1,-1));
        refresh();
    }

    @Override protected void onAttachedToWindow() {
        super.onAttachedToWindow();
        requestApplyInsets();
    }

    void refresh() {
        int completed = progress.completedLevel(), nextLevel = progress.nextLevel();
        int first = QuickTowersProgress.firstLevel(selectedMap), last = first + levels.length - 1;
        int playable = levelToPlay();
        int mapCompleted = Math.max(0, Math.min(levels.length, completed - first + 1));
        overall.setText(completed + " / " + QuickTowersProgress.LAST_LEVEL + " levels completed");
        mapName.setText(MapLevelCatalog.get(getContext()).level(selectedMap).name);
        mapProgress.setText("Levels " + first + "–" + last + " · " + mapCompleted + " / " + levels.length
                + " complete · " + QuickTowersProgress.wavesForMap(selectedMap) + " waves per level");
        for (int i = 0; i < levels.length; i++) {
            int level = first + i;
            boolean done = level <= completed, upcoming = level == nextLevel && !done;
            boolean unlocked = progress.canPlayLevel(level);
            boolean selected = level == playable;
            TextView cell = levels[i];
            cell.setText(levelLabel(level, !unlocked));
            cell.setContentDescription("Level " + level + (done ? ", completed" : upcoming ? ", next level" : ", locked"));
            cell.setEnabled(unlocked);
            cell.setSelected(selected);
            cell.setTextColor(selected ? TowersTheme.ON_PRIMARY : done ? COMPLETE : upcoming ? TowersTheme.TEXT : TowersTheme.DISABLED);
            GradientDrawable fill = new GradientDrawable();
            fill.setCornerRadius(dp(5));
            fill.setColor(selected ? TowersTheme.PRIMARY : done ? 0xFF1D3227 : TowersTheme.PANEL);
            fill.setStroke(dp(1), selected || upcoming ? TowersTheme.PRIMARY : done ? 0xFF456B55 : TowersTheme.CONTROL);
            cell.setBackground(TowersTheme.control(getContext(),selected?TowersTheme.PRIMARY:TowersTheme.CONTROL,0));
        }

        Set<String> finished = new HashSet<>();
        for (String map : QuickTowersProgress.MAPS) {
            if (completed >= QuickTowersProgress.firstLevel(map) + levels.length - 1) finished.add(map);
        }
        maps.setCompletedMaps(finished);
        int index = maps.selectedIndex();
        previous.setEnabled(index > 0);
        next.setEnabled(index + 1 < maps.pageCount());
        position.setText("Map " + (index + 1) + " / " + maps.pageCount());

        start.setEnabled(playable > 0);
        start.setText(playable == 0 ? "MAP LOCKED"
                : (playable <= completed ? "REPLAY LEVEL " : "PLAY LEVEL ") + playable);
        access.setText(playable == 0 ? "Complete level " + (first - 1) + " to unlock this map." : "");
        access.setVisibility(playable == 0 ? VISIBLE : GONE);
    }

    private int levelToPlay() {
        int first = QuickTowersProgress.firstLevel(selectedMap);
        if (selectedLevel >= first && selectedLevel < first + levels.length && progress.canPlayLevel(selectedLevel)) {
            return selectedLevel;
        }
        return progress.defaultLevelForMap(selectedMap);
    }

    private CharSequence levelLabel(int level, boolean locked) {
        if (!locked) return String.valueOf(level);
        Drawable icon = getContext().getDrawable(R.drawable.wt_level_lock).mutate();
        icon.setBounds(0, 0, dp(18), dp(18));
        SpannableString label = new SpannableString("\uFFFC\u00A0" + level);
        int alignment = android.os.Build.VERSION.SDK_INT >= 29 ? ImageSpan.ALIGN_CENTER : ImageSpan.ALIGN_BASELINE;
        label.setSpan(new ImageSpan(icon, alignment), 0, 1, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        return label;
    }

    private void addWithGap(LinearLayout parent, View view, int gap) {
        LayoutParams params = new LayoutParams(-1, -2);
        params.topMargin = dp(gap);
        parent.addView(view, params);
    }

    private TextView text(String label, int size, int color) {
        TextView text = new TextView(getContext());
        text.setText(label);
        text.setTextSize(size);
        text.setTextColor(color);
        text.setIncludeFontPadding(false);
        return text;
    }

    private Button button(String label, boolean primary) {
        Button button = new Button(getContext());
        button.setText(label);
        button.setAllCaps(false);
        button.setTypeface(face);
        button.setTextSize(primary ? 16 : 14);
        button.setTextColor(TowersTheme.buttonText(primary));
        button.setMinWidth(0);
        button.setMinimumWidth(0);
        button.setMinHeight(0);
        button.setMinimumHeight(0);
        button.setSingleLine(true);
        button.setPadding(dp(7), 0, dp(7), 0);
        button.setAutoSizeTextTypeUniformWithConfiguration(10, primary ? 16 : 14, 1, android.util.TypedValue.COMPLEX_UNIT_SP);
        button.setBackgroundTintList(null);
        button.setStateListAnimator(null);
        button.setBackground(new RippleDrawable(ColorStateList.valueOf(primary ? TowersTheme.PRIMARY_RIPPLE : TowersTheme.RIPPLE),
                TowersTheme.control(getContext(), primary ? TowersTheme.PRIMARY : TowersTheme.CONTROL, 6), null));
        return button;
    }

    private int dp(int value) { return Math.round(value * getResources().getDisplayMetrics().density); }
}
