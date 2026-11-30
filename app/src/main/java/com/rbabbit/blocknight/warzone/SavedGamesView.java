package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Typeface;
import android.graphics.drawable.RippleDrawable;
import android.text.TextUtils;
import android.view.Gravity;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.ImageButton;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.text.DateFormat;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/** Phone save slots. Loading/deleting bytes belongs to SaveGameStore/MainActivity. */
final class SavedGamesView extends FrameLayout {
    interface Actions {
        void load(String id);
        void delete(String id);
        void close();
    }

    private static final int INK = TowersTheme.TEXT, MUTED = TowersTheme.SECONDARY;
    private final Actions actions;
    private final Typeface face;
    private final LinearLayout panel, rows;
    private final ScrollView scroll;
    private final TextView status;
    private JSONArray saves = new JSONArray();
    private WarTableScene scene;private TextView selectedDetail;private android.widget.ImageView selectedPreview;private String selectedId="";
    private android.view.View listPaper,selectionPaper,selectionTitle;
    private String confirming = "", busyId = "";

    SavedGamesView(Context context, JSONArray saves, Actions actions) {
        this(context, saves, actions, false);
    }

    SavedGamesView(Context context, JSONArray saves, Actions actions, boolean campaign) {
        this(context, saves, actions, campaign ? "campaign" : "towers");
    }

    SavedGamesView(Context context, JSONArray saves, Actions actions, String mode) {
        super(context);
        this.actions = actions;
        face = WarTable.face(context);
        WarTable.install(this);
        setClickable(true);
        setFocusableInTouchMode(true);
        setOnClickListener(v -> actions.close());
        panel = new LinearLayout(context);
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(16), dp(8), dp(16), dp(12));
        panel.setBackground(WarTable.paper(context));
        panel.setClickable(true);
        panel.setOnClickListener(v -> { });
        addView(panel, new LayoutParams(dp(520), dp(360), Gravity.CENTER));

        LinearLayout header = new LinearLayout(context);
        header.setGravity(Gravity.CENTER_VERTICAL);
        TextView title = copy("quick".equals(mode) ? "QUICK GAME SAVES" : "challenge".equals(mode) ? "CHALLENGE SAVES" : "survival".equals(mode) ? "SURVIVAL SAVES" : "ffa".equals(mode) ? "FFA SAVES" : "campaign".equals(mode) ? "CAMPAIGN SAVES" : "SAVED GAMES", 20, INK);
        title.setTypeface(face);
        title.setSingleLine(true);
        title.setEllipsize(TextUtils.TruncateAt.END);
        header.addView(title, new LinearLayout.LayoutParams(0, -2, 1));
        Button close = new Button(context);
        close.setText(GameLanguage.text("BACK")); close.setTypeface(face); close.setTextColor(INK);
        
        
        close.setBackgroundTintList(null);
        close.setBackground(new RippleDrawable(ColorStateList.valueOf(TowersTheme.RIPPLE),
                TowersTheme.control(context, TowersTheme.CONTROL, 5), null));
        close.setPadding(dp(12), dp(12), dp(12), dp(12));
        close.setContentDescription(GameLanguage.text("Back from saved games"));
        close.setOnClickListener(v -> actions.close());
        header.addView(close, new LinearLayout.LayoutParams(dp(48), dp(48)));
        panel.addView(header, new LinearLayout.LayoutParams(-1, dp(48)));
        TextView hint = copy("Saved on this phone. Load a match to continue playing.", 12, MUTED);
        hint.setPadding(0, 0, 0, dp(8));
        panel.addView(hint, new LinearLayout.LayoutParams(-1, -2));
        scroll = new ScrollView(context);
        scroll.setOverScrollMode(OVER_SCROLL_NEVER);
        scroll.setVerticalScrollBarEnabled(false);
        rows = new LinearLayout(context);
        rows.setOrientation(LinearLayout.VERTICAL);
        scroll.addView(rows, new ScrollView.LayoutParams(-1, -2));
        panel.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));
        status = copy("", 12, MUTED);
        status.setMaxLines(3);
        status.setAccessibilityLiveRegion(ACCESSIBILITY_LIVE_REGION_POLITE);
        status.setPadding(0, dp(4), 0, 0);
        panel.addView(status, new LinearLayout.LayoutParams(-1, -2));
        scene=new WarTableScene(context);scene.chrome(title.getText().toString(),close);
        scene.text(hint,14,false);scene.text(status,12,false);
        LinearLayout listing=scene.column(hint);scene.fill(listing,scroll);scene.add(listing,status,-2);
        selectedPreview=new android.widget.ImageView(context);selectedPreview.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
        selectedDetail=scene.label("Select a saved match",14,false);
        selectionTitle=scene.label("SELECTED SAVE",18,true);
        LinearLayout details=scene.column(selectionTitle);scene.add(details,selectedPreview,150);scene.add(details,selectedDetail,-2);
        listPaper=scene.panel(listing,null);selectionPaper=scene.panel(scene.scroll(details),null);
        scene.page(scene.split(listPaper,selectionPaper,.62f,.56f));
        removeAllViews();addView(scene,new LayoutParams(-1,-1));
        refresh(saves);
    }

    void refresh(JSONArray values) {
        // Keep metadata independent from the mutable store response.
        try { saves = values == null ? new JSONArray() : new JSONArray(values.toString()); }
        catch (JSONException invalid) { showError("The saved games list could not be read."); return; }
        confirming = "";
        busyId = "";
        boolean selectedExists = false;
        for (int i = 0; i < saves.length(); i++) {
            JSONObject row = saves.optJSONObject(i);
            if (row != null && selectedId.equals(row.optString("id"))) selectedExists = true;
        }
        if (!selectedExists) selectedId = "";
        status.setTextColor(MUTED);
        status.setText(GameLanguage.text(saves.length() == 0 ? "" : saves.length() + (saves.length() == 1 ? " saved match" : " saved matches")));
        render();
    }

    void showError(String message) {
        busyId = "";
        status.setTextColor(INK);
        status.setText(GameLanguage.text(message == null ? "The saved game could not be opened." : message));
        render();
    }

    private void render() {
        int previousY = scroll.getScrollY();
        rows.removeAllViews();
        int valid = 0;
        for (int i = 0; i < saves.length(); i++) {
            JSONObject save = saves.optJSONObject(i);
            if (save == null || save.optString("id", "").isEmpty()) continue;
            valid++;
            String id = save.optString("id"), name = save.optString("mapName", "Saved match");
            if ("campaign".equals(save.optString("mode")))
                name = BattleLaunchSpec.campaignChapter(save.optString("nativeLevel"));
            String difficulty = save.optString("difficulty", "");
            int wave = Math.max(0, save.optInt("wave", 0));
            int total = Math.max(0, save.optInt("totalWaves", 0));
            long savedAt = save.optLong("savedAt", 0);
            boolean ask = id.equals(confirming), busy = !busyId.isEmpty();
            LinearLayout row = new LinearLayout(getContext());
            row.setTag(id);
            row.setGravity(Gravity.CENTER_VERTICAL);
            row.setPadding(dp(4), dp(10), dp(4), dp(10));
            row.setMinimumHeight(dp(72));
            row.setBackground(WarTable.row(getContext(),ask||id.equals(selectedId)));
            LinearLayout labels = new LinearLayout(getContext());
            labels.setOrientation(LinearLayout.VERTICAL);
            TextView map = copy(name, 16, INK);
            map.setTag("wt-heading");
            map.setTypeface(WarTable.face(getContext()));
            labels.addView(map, new LinearLayout.LayoutParams(-1, -2));
            int bots = save.optInt("bots", FfaMapCatalog.playerCount(save.optString("mapId")) - 1);
            String detail = difficulty.isEmpty() ? "" : difficulty.toUpperCase(Locale.ROOT) + " · ";
            detail += "campaign".equals(save.optString("mode"))
                    ? "Campaign checkpoint"
                    : "challenge".equals(save.optString("mode")) ? "Dumbot25a · "
                        + ("rockets".equals(save.optString("weapon")) ? "Rockets" : "Cannon")
                    : "ffa".equals(save.optString("mode")) ? bots + " "
                        + BattleLaunchSpec.ffaBotName(save.optString("botType")) + (bots == 1 ? " bot" : " bots")
                        + ("teams".equals(save.optString("gameType")) ? " · Teams" : " · Free for all")
                    : "Wave " + wave + (total > 0 ? " / " + total : "");
            TextView progress = copy(detail, 12, INK);
            progress.setPadding(0, dp(3), 0, 0);
            labels.addView(progress, new LinearLayout.LayoutParams(-1, -2));
            if (savedAt > 0) {
                DateFormat format = new SimpleDateFormat("d MMM, HH:mm", Locale.getDefault());
                TextView date = copy(format.format(new Date(savedAt)), 11, MUTED);
                date.setPadding(0, dp(3), 0, 0);
                labels.addView(date, new LinearLayout.LayoutParams(-1, -2));
            }
            if (ask) {
                TextView question = copy("Delete this saved match?", 12, INK);
                question.setPadding(0, dp(5), 0, 0);
                labels.addView(question, new LinearLayout.LayoutParams(-1, -2));
            }
            android.widget.ImageView thumbnail=new android.widget.ImageView(getContext());thumbnail.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
            final android.graphics.Bitmap preview=WarTable.savedPreview(getContext(),save.optString("mode"),save.optString("mapId"));
            thumbnail.setImageBitmap(preview);row.addView(thumbnail,new LinearLayout.LayoutParams(dp(52),dp(52)));
            final String selectedName=name,selectedCopy=detail;
            Runnable select=()->{selectedId=id;selectedPreview.setImageBitmap(preview);selectedDetail.setText(GameLanguage.text(selectedName+"\n\n"+selectedCopy+"\nContinue your saved match."));for(int index=0;index<rows.getChildCount();index++){android.view.View item=rows.getChildAt(index);item.setBackground(WarTable.row(getContext(),id.equals(item.getTag())));}};
            row.setOnClickListener(v->select.run());if(selectedId.isEmpty()||selectedId.equals(id))select.run();
            row.addView(labels, new LinearLayout.LayoutParams(0, -2, 1));
            Button load = RewardsView.action(getContext(), face, ask ? "KEEP" : "LOAD", !ask);
            load.setTextSize(13);
            load.setEnabled(!busy);
            load.setContentDescription(GameLanguage.text(ask ? "Keep saved match " + name : "Load " + name + ", " + detail));
            load.setOnClickListener(v -> {
                if (!busyId.isEmpty()) return;
                if (id.equals(confirming)) { confirming = ""; render(); return; }
                busyId = id;
                status.setTextColor(MUTED);
                status.setText(GameLanguage.text("Loading saved match…"));
                render();
                actions.load(id);
            });
            LinearLayout.LayoutParams loadParams = new LinearLayout.LayoutParams(dp(64), dp(48));
            loadParams.leftMargin = dp(10);
            row.addView(load, loadParams);
            Button delete = RewardsView.action(getContext(), face, "DELETE", ask);
            delete.setTextSize(12);
            delete.setEnabled(!busy);
            delete.setContentDescription(GameLanguage.text((ask ? "Confirm deletion of " : "Delete ") + name + " saved match"));
            delete.setOnClickListener(v -> {
                if (!busyId.isEmpty()) return;
                if (!id.equals(confirming)) { confirming = id; render(); return; }
                busyId = id;
                status.setTextColor(MUTED);
                status.setText(GameLanguage.text("Deleting saved match…"));
                render();
                actions.delete(id);
            });
            LinearLayout.LayoutParams deleteParams = new LinearLayout.LayoutParams(dp(64), dp(48));
            deleteParams.leftMargin = dp(6);
            row.addView(delete, deleteParams);
            rows.addView(row, new LinearLayout.LayoutParams(-1, -2));
            row.setBackground(WarTable.row(getContext(),ask||id.equals(selectedId)));
        }
        boolean isEmpty=valid==0;
        if(scene!=null){
            int visible=isEmpty?GONE:VISIBLE;
            selectionPaper.setVisibility(visible);selectionTitle.setVisibility(visible);
            selectedPreview.setVisibility(visible);selectedDetail.setVisibility(visible);
            scene.detailVisible(!isEmpty);
            scene.heightLimit(isEmpty?190:Math.min(480,Math.max(312,144+valid*84)));
            status.setVisibility(status.getText().length()==0?GONE:VISIBLE);
        }
        if (valid == 0) {
            selectedId="";
            TextView empty = copy("No saved games yet. Use SAVE in the game header to keep a match on this phone.", 14, MUTED);
            empty.setPadding(dp(4), dp(20), dp(4), dp(20));
            rows.addView(empty, new LinearLayout.LayoutParams(-1, -2));
        }
        scroll.post(() -> scroll.scrollTo(0, previousY));
    }

    @Override protected void onMeasure(int width, int height) {
        int w = MeasureSpec.getSize(width), h = MeasureSpec.getSize(height);
        if(scene!=null){super.onMeasure(width,height);return;}
        LayoutParams params = (LayoutParams) panel.getLayoutParams();
        int panelWidth = Math.max(0, Math.min(w - dp(24), Math.max(dp(400), Math.round(w * .90f))));
        int panelHeight = Math.max(0, Math.max(0, h - dp(40)));
        if (params.width != panelWidth || params.height != panelHeight) {
            params.width = panelWidth;
            params.height = panelHeight;
            panel.setLayoutParams(params);
        }
        super.onMeasure(width, height);
    }

    private TextView copy(String value, int size, int colour) {
        TextView text = new TextView(getContext());
        text.setText(GameLanguage.text(value)); text.setTextSize(size); text.setTextColor(colour); text.setIncludeFontPadding(false);
        return text;
    }
    private int dp(int value) { return Math.round(value * getResources().getDisplayMetrics().density); }
}
