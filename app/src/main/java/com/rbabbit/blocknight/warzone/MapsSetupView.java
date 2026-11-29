package com.rbabbit.blocknight.warzone;

import android.app.AlertDialog;
import android.content.Context;
import android.content.SharedPreferences;
import android.content.res.ColorStateList;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Typeface;
import android.graphics.drawable.RippleDrawable;
import android.os.Build;
import android.text.Editable;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.view.inputmethod.InputMethodManager;
import android.widget.AdapterView;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.ImageButton;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.Spinner;
import android.widget.TextView;
import android.widget.Toast;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.json.JSONArray;
import org.json.JSONObject;

/** Searchable, scrolling official map chooser; downloads only the selected map. */
final class MapsSetupView extends FrameLayout {
    interface Actions {
        void start(JSONObject installedMap, String difficulty, String botType, int[] teams);
        void back();
        void saves();
    }
    private final android.util.LruCache<String, Bitmap> thumbnails = new android.util.LruCache<>(48);
    private final java.util.Set<String> pendingThumbnails = new java.util.HashSet<>();
    private final java.util.concurrent.ThreadPoolExecutor thumbnailWorker = new java.util.concurrent.ThreadPoolExecutor(2,2,0L,java.util.concurrent.TimeUnit.MILLISECONDS,new java.util.concurrent.ArrayBlockingQueue<>(24));
    private static final Object[] PREVIEW_LOCKS = previewLocks();
    private final Button[] difficultyChoices = new Button[3];
    private android.widget.BaseAdapter mapAdapter;
    private final MapsStore store;
    private final Actions actions;
    private final Typeface face;
    private final SharedPreferences preferences;
    private final ExecutorService worker = Executors.newSingleThreadExecutor(), previews = Executors.newSingleThreadExecutor();
    private Future<?> previewWork;
    private final android.widget.ListView rows;
    private final Spinner sizes, gameType, bot, difficulty;
    private final EditText search;
    private final TextView status, pageLabel, mapName, mapFacts, mapCredits, opponentFacts;
    private final ImageView preview;
    private final TextView bestTime;
    private final Button play, teamButton;
    private List<MapsStore.Entry> catalogue = Collections.emptyList(), filtered = Collections.emptyList();
    private MapsStore.Entry selected;
    private int[] teamIds;
    private boolean active = true, busy, syncingGameType;
    private AlertDialog teamDialog;

    MapsSetupView(Context context, MapsStore store, Actions actions) {
        super(context); this.store=store;this.actions=actions;
        preferences=context.getSharedPreferences("maps-setup",Context.MODE_PRIVATE);face=WarTable.face(context);
        WarTable.install(this);setClickable(true);
        Button back=button("BACK",false);back.setOnClickListener(v->{hideKeyboard();actions.back();});
        Button saves=button("SAVES",false);saves.setContentDescription(GameLanguage.text("Open FFA and Maps saved games"));
        saves.setOnClickListener(v->{hideKeyboard();actions.saves();});
        search=new EditText(context);search.setTextSize(12);search.setSingleLine(true);search.setTextColor(TowersTheme.TEXT);
        search.setHintTextColor(TowersTheme.SECONDARY);search.setHint(GameLanguage.text("Search maps"));search.setContentDescription(GameLanguage.text("Search maps by name or author"));
        search.setImeOptions(android.view.inputmethod.EditorInfo.IME_ACTION_DONE|android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI|android.view.inputmethod.EditorInfo.IME_FLAG_NO_FULLSCREEN);
        search.setPadding(dp(8),0,dp(8),0);search.setBackground(compactPlate(false));
        search.setOnEditorActionListener((v,id,event)->{hideKeyboard();search.clearFocus();return true;});
        sizes=spinner(new String[]{"All players","2 players","3 players","4 players","5 players","6 players","7 players","8 players","9 players","10 players","Downloaded"});
        sizes.setContentDescription(GameLanguage.text("Filter maps by player count or downloaded maps"));
        pageLabel=text("",11,TowersTheme.SECONDARY);pageLabel.setTypeface(WarTable.body(context));pageLabel.setSingleLine(true);
        status=text("",11,TowersTheme.SECONDARY);status.setMaxLines(2);status.setVisibility(GONE);status.setAccessibilityLiveRegion(ACCESSIBILITY_LIVE_REGION_POLITE);
        rows=new android.widget.ListView(context);rows.setContentDescription(GameLanguage.text("Game maps. Scroll to browse."));
        rows.setDivider(new android.graphics.drawable.ColorDrawable(0xffb99d73));rows.setDividerHeight(dp(1));rows.setCacheColorHint(android.graphics.Color.TRANSPARENT);
        rows.setVerticalScrollBarEnabled(true);rows.setScrollbarFadingEnabled(false);rows.setChoiceMode(android.widget.ListView.CHOICE_MODE_SINGLE);
        mapAdapter=new android.widget.BaseAdapter(){
            public int getCount(){return filtered.size();}public Object getItem(int i){return filtered.get(i);}public long getItemId(int i){return filtered.get(i).id.hashCode();}
            public boolean areAllItemsEnabled(){return false;}public boolean isEnabled(int i){return !busy;}
            public View getView(int i,View recycled,ViewGroup parent){MapTile tile=recycled instanceof MapTile?(MapTile)recycled:new MapTile();tile.bind(filtered.get(i));return tile;}
        };
        rows.setAdapter(mapAdapter);rows.setOnItemClickListener((parent,view,position,id)->{if(!busy){hideKeyboard();select(filtered.get(position));}});
        rows.setOnScrollListener(new android.widget.AbsListView.OnScrollListener(){
            public void onScrollStateChanged(android.widget.AbsListView v,int state){}
            public void onScroll(android.widget.AbsListView v,int first,int visible,int total){int end=first+visible;if(visible>1&&v.getChildAt(visible-1).getBottom()>v.getHeight())end--;pageLabel.setText(GameLanguage.text(total==0?"0 maps":(first+1)+"–"+Math.min(end,total)+" of "+total+" maps"));}
        });
        mapName=text("Choose a map",23,TowersTheme.TEXT);mapName.setTag("wt-heading");mapName.setAllCaps(true);mapName.setTypeface(face);mapName.setSingleLine(true);mapName.setEllipsize(android.text.TextUtils.TruncateAt.END);
        mapFacts=text("",10,TowersTheme.SECONDARY);mapFacts.setMaxLines(2);
        mapCredits=text("",10,TowersTheme.SECONDARY);mapCredits.setGravity(Gravity.CENTER);mapCredits.setMaxLines(2);
        opponentFacts=text("",10,TowersTheme.SECONDARY);opponentFacts.setSingleLine(true);opponentFacts.setEllipsize(android.text.TextUtils.TruncateAt.END);
        preview=new ImageView(context);preview.setScaleType(ImageView.ScaleType.FIT_CENTER);preview.setContentDescription(GameLanguage.text("Selected map preview"));
        gameType=spinner(new String[]{"FFA","Teams"});gameType.setContentDescription(GameLanguage.text("Game type: free for all or teams"));
        teamButton=button("Set teams",false);teamButton.setVisibility(GONE);teamButton.setOnClickListener(v->openTeamSetup());
        gameType.setOnItemSelectedListener(selection(()->{if(syncingGameType||selected==null||busy)return;teamButton.setVisibility(gameType.getSelectedItemPosition()==1?VISIBLE:GONE);saveTeamSetup();updateSelectedFacts();}));
        String[] names=new String[MapsBotCatalog.ALL.size()];for(int i=0;i<names.length;i++)names[i]=MapsBotCatalog.ALL.get(i).name;
        bot=spinner(names);bot.setContentDescription(GameLanguage.text("Opponent bot"));String preferred=preferences.getString("bot","cobra");
        for(int i=0;i<names.length;i++)if(MapsBotCatalog.ALL.get(i).id.equals(preferred))bot.setSelection(i);
        difficulty=spinner(new String[]{"Easy","Medium","Hard"});difficulty.setContentDescription(GameLanguage.text("Bot difficulty"));
        String level=preferences.getString("difficulty","easy");difficulty.setSelection("hard".equals(level)?2:"medium".equals(level)?1:0);
        for(int i=0;i<3;i++){final int choice=i;difficultyChoices[i]=button(new String[]{"Easy","Medium","Hard"}[i],false);difficultyChoices[i].setContentDescription("Difficulty "+difficultyChoices[i].getText());difficultyChoices[i].setOnClickListener(v->{difficulty.setSelection(choice);updateDifficultyChoices();updateSelectedFacts();});}
        bot.setOnItemSelectedListener(selection(this::updateSelectedFacts));
        difficulty.setOnItemSelectedListener(selection(()->{updateDifficultyChoices();updateSelectedFacts();}));
        play=button("DOWNLOAD & PLAY",true);play.setEnabled(false);play.setOnClickListener(v->downloadAndPlay());bestTime=MapMenu.timeLabel(context);
        WarTableScene scene=new WarTableScene(context);scene.chrome("SELECT GAME MAP",back);scene.heightLimit(0);
        scene.page(new BrowserPage(saves));scene.footerActions(play);addView(scene,new LayoutParams(-1,-1));
        search.addTextChangedListener(new TextWatcher(){public void beforeTextChanged(CharSequence s,int a,int c,int f){}public void afterTextChanged(Editable e){}public void onTextChanged(CharSequence s,int a,int b,int c){filter();}});
        sizes.setOnItemSelectedListener(selection(this::filter));updateDifficultyChoices();
        catalogue=store.cachedCatalog();if(catalogue.isEmpty())catalogue=store.installedEntries();filter();refresh();
    }

    private android.graphics.drawable.Drawable compactPlate(boolean selected){return new android.graphics.drawable.InsetDrawable(WarTable.plate(getContext(),selected),0,dp(6),0,dp(6));}
    private void updateDifficultyChoices(){for(int i=0;i<difficultyChoices.length;i++){Button v=difficultyChoices[i];if(v==null)continue;boolean on=i==difficulty.getSelectedItemPosition();v.setSelected(on);v.setBackground(new RippleDrawable(ColorStateList.valueOf(TowersTheme.RIPPLE),compactPlate(on),null));v.setEnabled(!busy);}}
    private static Object[] previewLocks(){Object[] locks=new Object[32];for(int i=0;i<locks.length;i++)locks[i]=new Object();return locks;}
    private Bitmap previewBitmap(MapsStore.Entry entry)throws Exception{
        synchronized(PREVIEW_LOCKS[(entry.id.hashCode()&0x7fffffff)%PREVIEW_LOCKS.length]){byte[] bytes=store.preview(entry);return WarTable.mapPreview(BitmapFactory.decodeByteArray(bytes,0,bytes.length));}
    }

    private void refresh() {
        if (busy || !active) return;
        showStatus(catalogue.isEmpty() ? "Loading maps…" : "");
        worker.execute(() -> {
            try {
                List<MapsStore.Entry> result = store.refreshCatalog();
                post(() -> { if (!active) return; catalogue = result; filter(); if (!busy) showStatus(""); });
            } catch (Exception error) {
                post(() -> { if (!active) return; if (!busy) showStatus((catalogue.isEmpty() ? "" : "Using saved maps. ") + message(error)); });
            }
        });
    }

    private void filter() {
        if (sizes == null || search == null) return;
        String query = search.getText().toString().trim().toLowerCase(Locale.ROOT); int group = sizes.getSelectedItemPosition();
        List<MapsStore.Entry> list = new ArrayList<>();
        for (MapsStore.Entry e : catalogue) {
            if (group == 10 && !store.isInstalled(e)) continue;
            if (group > 0 && group < 10 && e.players != group + 1) continue;
            if (!query.isEmpty() && !(e.name + " " + e.author).toLowerCase(Locale.ROOT).contains(query)) continue;
            list.add(e);
        }
        filtered = list;
        MapsStore.Entry choice = null;
        String preferred = selected != null ? selected.id : preferences.getString("map", "");
        for (MapsStore.Entry entry : filtered) if (entry.id.equals(preferred)) { choice = entry; break; }
        if (choice == null && !filtered.isEmpty()) choice = filtered.get(0);
        if (choice != null && (selected == null || !selected.id.equals(choice.id))) select(choice);
        else if (choice == null) {
            selected = null; mapName.setText(GameLanguage.text("Choose a map")); mapFacts.setText(GameLanguage.text("")); mapCredits.setText(GameLanguage.text("")); opponentFacts.setText(GameLanguage.text(""));
            gameType.setEnabled(false); teamButton.setVisibility(GONE);
            preview.setImageDrawable(null); play.setEnabled(false); bestTime.setText(GameLanguage.text(""));
            if (previewWork != null) previewWork.cancel(true);
        }
        renderRows();
        if(selected!=null)for(int i=0;i<filtered.size();i++)if(filtered.get(i).id.equals(selected.id)){rows.setSelection(i);break;}
    }

    private void renderRows(){if(mapAdapter!=null)mapAdapter.notifyDataSetChanged();if(filtered.isEmpty())pageLabel.setText(GameLanguage.text("0 maps"));}

    private void showStatus(String message) {
        status.setText(GameLanguage.text(message)); status.setVisibility(message.isEmpty() ? GONE : VISIBLE);
    }

    private void select(MapsStore.Entry entry) {
        selected = entry; preferences.edit().putString("map", entry.id).apply();
        loadTeamSetup(entry);
        mapName.setText(entry.name); mapCredits.setText(GameLanguage.text(entry.author + " · " + entry.license));
        mapCredits.setContentDescription(GameLanguage.text("By " + entry.author + ". " + entry.license + ". Source: maps.wz2100.net"));
        preview.setContentDescription(entry.name + ", " + entry.width + " by " + entry.height + ", " + entry.oilWells + " oil wells");
        updateSelectedFacts(); renderRows(); preview.setImageDrawable(null);
        if (previewWork != null) previewWork.cancel(true);
        previewWork = previews.submit(() -> {
            try {
                Bitmap image = previewBitmap(entry);
                post(() -> { if (active && selected != null && selected.id.equals(entry.id)) preview.setImageBitmap(image); });
            } catch (Exception ignored) { }
        });
    }

    private void updateSelectedFacts() {
        if (selected == null || mapFacts == null || bot == null) return;
        MapMenu.showTime(bestTime, "maps", selected.id, difficulty.getSelectedItem().toString());
        boolean locked = MapMenu.locked(getContext(), "maps", selected.id);
        mapFacts.setText(GameLanguage.text(selected.players + " players · " + selected.width + " × " + selected.height));
        String opponents = gameType.getSelectedItemPosition() == 1
                ? teamSummary(teamIds) : "You + " + (selected.players - 1) + (selected.players == 2 ? " bot" : " bots");
        opponentFacts.setText(GameLanguage.text(opponents
                + " · VTOL on" + (selected.scavengers > 0 ? " · Scavengers" : "")));
        play.setText(GameLanguage.text(locked ? "WATCH AD TO PLAY TODAY" : store.isInstalled(selected) ? "PLAY" : "DOWNLOAD & PLAY"));
        play.setContentDescription((locked ? "Watch ad to play today: " :
                store.isInstalled(selected) ? "Play " : "Download and play ") + selected.name);
        play.setEnabled(!busy && selected.supported());
    }
    void refreshMapAccess() { updateSelectedFacts(); }

    private void loadTeamSetup(MapsStore.Entry entry) {
        teamIds = defaultTeams(entry.players);
        try {
            JSONArray saved = new JSONArray(preferences.getString("teams." + entry.id, "[]"));
            int[] restored = new int[saved.length()];
            for (int i = 0; i < restored.length; i++) restored[i] = saved.getInt(i);
            teamIds = MapsTeamSetup.validate(restored, entry.players);
        } catch (Exception ignored) { }
        syncingGameType = true;
        boolean teams = "teams".equals(preferences.getString("game-type." + entry.id, "ffa"));
        gameType.setSelection(teams ? 1 : 0); gameType.setEnabled(!busy);
        teamButton.setVisibility(teams ? VISIBLE : GONE); teamButton.setEnabled(!busy);
        syncingGameType = false;
    }

    private void saveTeamSetup() {
        if (selected == null || teamIds == null) return;
        JSONArray saved = new JSONArray();
        for (int team : teamIds) saved.put(team);
        preferences.edit().putString("game-type." + selected.id, gameType.getSelectedItemPosition() == 1 ? "teams" : "ffa")
                .putString("teams." + selected.id, saved.toString()).apply();
    }

    private static int[] defaultTeams(int players) {
        int[] result = new int[players];
        for (int i = (players + 1) / 2; i < players; i++) result[i] = 1;
        return result;
    }

    private static String teamSummary(int[] teams) {
        int[] counts = new int[teams.length];
        for (int team : teams) counts[team]++;
        StringBuilder result = new StringBuilder();
        for (int count : counts) if (count > 0) {
            if (result.length() > 0) result.append('v');
            result.append(count);
        }
        return result + " · Team " + (char) ('A' + teams[0]);
    }

    private void openTeamSetup() {
        if (busy || selected == null || gameType.getSelectedItemPosition() != 1 || teamDialog != null) return;
        hideKeyboard();
        final MapsStore.Entry entry = selected;
        final int[] working = teamIds.clone();
        final List<int[]> presets = new ArrayList<>();
        final List<String> presetNames = new ArrayList<>();
        presets.add(null); presetNames.add("Custom");
        int[] balanced = defaultTeams(entry.players);
        presets.add(balanced); presetNames.add(((entry.players + 1) / 2) + "v" + (entry.players / 2));
        for (int groups = 3; groups <= entry.players / 2; groups++) {
            if (entry.players % groups != 0) continue;
            int size = entry.players / groups;
            int[] preset = new int[entry.players];
            StringBuilder label = new StringBuilder();
            for (int i = 0; i < preset.length; i++) preset[i] = i / size;
            for (int i = 0; i < groups; i++) { if (i > 0) label.append('v'); label.append(size); }
            presets.add(preset); presetNames.add(label.toString());
        }
        LinearLayout content = column(); content.setPadding(dp(18), dp(10), dp(18), dp(8));
        content.setBackground(WarTable.paper(getContext()));
        TextView explanation = text("Slots follow the map’s starting positions.", 12, TowersTheme.SECONDARY);
        content.addView(explanation, new LinearLayout.LayoutParams(-1, -2));
        Spinner preset = spinner(presetNames.toArray(new String[0])); preset.setContentDescription(GameLanguage.text("Team layout preset"));
        LinearLayout.LayoutParams presetParams = new LinearLayout.LayoutParams(-1, dp(38)); presetParams.topMargin = dp(8);
        content.addView(preset, presetParams);
        String[] teamNames = new String[entry.players];
        for (int i = 0; i < teamNames.length; i++) teamNames[i] = "Team " + (char) ('A' + i);
        final Spinner[] slots = new Spinner[entry.players];
        final boolean[] changingPreset = {false};
        for (int i = 0; i < entry.players; i++) {
            final int slot = i;
            LinearLayout line = row();
            TextView label = text("Slot " + (i + 1) + (i == 0 ? " · You" : " · Bot"), 12, TowersTheme.TEXT);
            line.addView(label, weighted(1, dp(38), 0));
            slots[i] = spinner(teamNames); slots[i].setContentDescription(GameLanguage.text("Team for slot " + (i + 1) + (i == 0 ? ", you" : ", bot")));
            slots[i].setSelection(working[i]);
            slots[i].setOnItemSelectedListener(selection(() -> {
                int value = slots[slot].getSelectedItemPosition();
                if (working[slot] == value) return;
                working[slot] = value;
                if (!changingPreset[0]) preset.setSelection(0);
            }));
            line.addView(slots[i], weighted(1, dp(38), 8));
            LinearLayout.LayoutParams lineParams = new LinearLayout.LayoutParams(-1, -2); lineParams.topMargin = dp(5);
            content.addView(line, lineParams);
        }
        int currentPreset = 0;
        for (int i = 1; i < presets.size(); i++) if (Arrays.equals(working, presets.get(i))) currentPreset = i;
        preset.setSelection(currentPreset);
        preset.setOnItemSelectedListener(selection(() -> {
            int[] choice = presets.get(preset.getSelectedItemPosition());
            if (choice == null || Arrays.equals(working, choice)) return;
            changingPreset[0] = true;
            System.arraycopy(choice, 0, working, 0, working.length);
            for (int i = 0; i < slots.length; i++) slots[i].setSelection(working[i]);
            changingPreset[0] = false;
        }));
        ScrollView scroll = new ScrollView(getContext()); scroll.addView(content);
        AlertDialog dialog = new AlertDialog.Builder(getContext(), android.R.style.Theme_Material_Dialog_Alert)
                .setTitle(GameLanguage.text("Set teams")).setView(scroll).setPositiveButton(GameLanguage.text("Apply"), null).setNegativeButton(GameLanguage.text("Cancel"), null).create();
        teamDialog = dialog;
        dialog.setOnDismissListener(ignored -> { if (teamDialog == dialog) teamDialog = null; });
        dialog.setOnShowListener(ignored -> dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v -> {
            if (selected == null || !entry.id.equals(selected.id) || selected.players != entry.players) {
                dialog.dismiss(); Toast.makeText(getContext(), "Map changed. Open team setup again.", Toast.LENGTH_SHORT).show(); return;
            }
            try { teamIds = MapsTeamSetup.validate(working, entry.players); }
            catch (IllegalArgumentException error) { Toast.makeText(getContext(), "Choose at least two teams.", Toast.LENGTH_SHORT).show(); return; }
            saveTeamSetup(); updateSelectedFacts(); dialog.dismiss();
        }));
        dialog.show();
        if (dialog.getWindow() != null) dialog.getWindow().setLayout(Math.min(dp(430), Math.max(dp(240), getWidth() - dp(32))), -2);
    }

    private void downloadAndPlay() {
        if (busy || selected == null) return; hideKeyboard();
        final MapsStore.Entry entry = selected;
        if (!MapMenu.allow(getContext(), "maps", entry.id)) return;
        final String botId = MapsBotCatalog.ALL.get(bot.getSelectedItemPosition()).id;
        final String level = MapsBotCatalog.difficulty(difficulty.getSelectedItem().toString());
        final int[] teams;
        try { teams = gameType.getSelectedItemPosition() == 1 ? MapsTeamSetup.validate(teamIds, entry.players) : null; }
        catch (IllegalArgumentException error) { showStatus("Choose at least two teams before playing."); return; }
        preferences.edit().putString("bot", botId).putString("difficulty", level).apply();
        busy = true; setBusy(true); showStatus(store.isInstalled(entry) ? "Opening " + entry.name + "…" : "Downloading " + entry.name + "…");
        worker.execute(() -> {
            try {
                JSONObject installed = store.install(entry);
                post(() -> {
                    if (!active) return;
                    try {
                        FfaMapCatalog.registerDownloaded(installed);
                        busy = false;
                        setBusy(false);
                        actions.start(installed, level, botId, teams);
                    }
                    catch (Exception error) { busy = false; setBusy(false); showStatus(message(error)); }
                });
            } catch (Exception error) { post(() -> { if (active) { busy = false; setBusy(false); showStatus(message(error)); } }); }
        });
    }

    private void setBusy(boolean value) {
        play.setEnabled(!value && selected != null && selected.supported()); sizes.setEnabled(!value); search.setEnabled(!value);
        gameType.setEnabled(!value && selected != null); teamButton.setEnabled(!value);
        bot.setEnabled(!value); difficulty.setEnabled(!value); updateDifficultyChoices(); renderRows();
    }
    boolean dismissInput() {
        if (!search.hasFocus()) return false;
        hideKeyboard(); search.clearFocus();
        setFocusableInTouchMode(true); requestFocus();
        return true;
    }
    void close() { active = false; if (teamDialog != null) teamDialog.dismiss(); worker.shutdownNow(); previews.shutdownNow(); thumbnailWorker.shutdownNow(); hideKeyboard(); }
    @Override protected void onDetachedFromWindow() { close(); super.onDetachedFromWindow(); }
    @Override protected void onAttachedToWindow() { super.onAttachedToWindow(); requestApplyInsets(); }
    /** Layout is measured from actual available pixels; the header never inherits 48dp body fields. */
    private final class BrowserPage extends ViewGroup {
        final LinearLayout leftHeader=row(),rightHeader=row(),leftPane=column(),rightPane=column();
        final TextView typeLabel=text("Game type",12,TowersTheme.TEXT),levelLabel=text("Difficulty",12,TowersTheme.TEXT);
        final Button saves;int leftWidth,headerHeight;
        BrowserPage(Button saves){
            super(MapsSetupView.this.getContext());this.saves=saves;
            for(View v:new View[]{saves,search,sizes,gameType,bot,teamButton})if(v instanceof Button){Button b=(Button)v;b.setTextSize(12);b.setSingleLine(true);b.setPadding(dp(4),0,dp(4),0);b.setBackground(new RippleDrawable(ColorStateList.valueOf(TowersTheme.RIPPLE),compactPlate(false),null));}
            for(Button b:difficultyChoices){b.setSingleLine(false);b.setMaxLines(1);b.setHorizontallyScrolling(false);b.setAutoSizeTextTypeUniformWithConfiguration(10,12,1,android.util.TypedValue.COMPLEX_UNIT_SP);b.setPadding(dp(3),0,dp(3),0);}
            typeLabel.setTypeface(face);levelLabel.setTypeface(face);for(TextView label:new TextView[]{typeLabel,levelLabel}){label.setTag("wt-footer");label.setTextColor(0xffeee2bf);}typeLabel.setSingleLine(true);levelLabel.setSingleLine(true);
            leftHeader.addView(saves,new LinearLayout.LayoutParams(dp(54),dp(40)));
            leftHeader.addView(search,new LinearLayout.LayoutParams(0,dp(40),1));leftHeader.addView(sizes,new LinearLayout.LayoutParams(dp(104),dp(40)));
            rightHeader.setGravity(Gravity.END|Gravity.CENTER_VERTICAL);
            rightHeader.addView(levelLabel,new LinearLayout.LayoutParams(dp(55),-1));for(Button b:difficultyChoices)rightHeader.addView(b,new LinearLayout.LayoutParams(dp(52),dp(40)));
            for(LinearLayout h:new LinearLayout[]{leftHeader,rightHeader}){for(int i=1;i<h.getChildCount();i++)((LinearLayout.LayoutParams)h.getChildAt(i).getLayoutParams()).leftMargin=dp(4);addView(h);}
            for(LinearLayout panel:new LinearLayout[]{leftPane,rightPane}){panel.setBackground(WarTable.paper(getContext()));panel.setPadding(dp(12),dp(10),dp(12),dp(10));addView(panel);}
            leftPane.addView(rows,new LinearLayout.LayoutParams(-1,0,1));leftPane.addView(pageLabel,new LinearLayout.LayoutParams(-1,dp(24)));leftPane.addView(status,new LinearLayout.LayoutParams(-1,-2));
            rightPane.addView(mapFacts,new LinearLayout.LayoutParams(-1,-2));
            LinearLayout.LayoutParams image=new LinearLayout.LayoutParams(-1,0,1);image.topMargin=dp(4);image.bottomMargin=dp(4);rightPane.addView(preview,image);
            rightPane.addView(mapCredits,new LinearLayout.LayoutParams(-1,-2));rightPane.addView(opponentFacts,new LinearLayout.LayoutParams(-1,dp(18)));
            LinearLayout options=row();typeLabel.setText(GameLanguage.text("Mode"));typeLabel.setTag("wt-body");typeLabel.setTextColor(WarTable.INK);options.addView(typeLabel,new LinearLayout.LayoutParams(dp(32),-1));options.addView(gameType,new LinearLayout.LayoutParams(dp(64),-1));TextView opponent=text("Opponent",11,TowersTheme.TEXT);opponent.setTypeface(face);options.addView(opponent,new LinearLayout.LayoutParams(dp(48),-1));options.addView(bot,new LinearLayout.LayoutParams(0,-1,1));options.addView(teamButton,new LinearLayout.LayoutParams(dp(64),-1));rightPane.addView(options,new LinearLayout.LayoutParams(-1,dp(32)));

        }
        @Override protected void onMeasure(int ws,int hs){
            int w=MeasureSpec.getSize(ws),h=MeasureSpec.getSize(hs),gap=dp(12);leftWidth=Math.round((w-gap)*.43f);headerHeight=dp(40);
            boolean compact=w<dp(850);saves.getLayoutParams().width=dp(compact?48:54);sizes.getLayoutParams().width=dp(compact?88:104);gameType.getLayoutParams().width=dp(compact?64:80);levelLabel.getLayoutParams().width=dp(compact?48:55);
            for(Button v:difficultyChoices)v.getLayoutParams().width=dp(compact?44:52);
            int rightWidth=w-gap-leftWidth,bodyHeight=Math.max(1,h-headerHeight-dp(6));
            leftHeader.measure(exact(leftWidth),exact(headerHeight));rightHeader.measure(exact(rightWidth),exact(headerHeight));leftPane.measure(exact(leftWidth),exact(bodyHeight));rightPane.measure(exact(rightWidth),exact(bodyHeight));setMeasuredDimension(w,h);
        }
        @Override protected void onLayout(boolean changed,int l,int t,int r,int b){int x=leftWidth+dp(12),y=headerHeight+dp(6);leftHeader.layout(0,0,leftWidth,headerHeight);rightHeader.layout(x,0,getWidth(),headerHeight);leftPane.layout(0,y,leftWidth,getHeight());rightPane.layout(x,y,getWidth(),getHeight());}
        private int exact(int n){return MeasureSpec.makeMeasureSpec(Math.max(0,n),MeasureSpec.EXACTLY);}
    }

    private final class MapTile extends FrameLayout {
        final TextView name=text("",16,TowersTheme.TEXT),count=text("",12,TowersTheme.TEXT);
        final ImageView mini=new ImageView(getContext());MapsStore.Entry entry;
        MapTile(){super(MapsSetupView.this.getContext());setFocusable(false);setClickable(false);name.setTag("wt-heading");count.setTag("wt-body");name.setTypeface(face);name.setSingleLine(true);name.setEllipsize(android.text.TextUtils.TruncateAt.END);count.setGravity(Gravity.END|Gravity.CENTER_VERTICAL);mini.setScaleType(ImageView.ScaleType.FIT_CENTER);for(View v:new View[]{mini,name,count}){v.setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO);addView(v);}setLayoutParams(new android.widget.AbsListView.LayoutParams(-1,dp(44)));}
        void bind(MapsStore.Entry value){entry=value;name.setText(value.name);count.setText(GameLanguage.text(value.players+"p"));boolean on=selected!=null&&selected.id.equals(value.id);setSelected(on);setBackground(on?WarTable.row(getContext(),true):new android.graphics.drawable.ColorDrawable(android.graphics.Color.TRANSPARENT));setContentDescription(value.name+", "+value.players+" players"+(store.isInstalled(value)?", downloaded":""));Bitmap image=thumbnails.get(value.id);mini.setImageBitmap(image);
            if(image==null&&active&&pendingThumbnails.add(value.id))try{thumbnailWorker.execute(()->{Bitmap loaded=null;try{loaded=previewBitmap(value);}catch(Exception ignored){}final Bitmap result=loaded;post(()->{pendingThumbnails.remove(value.id);if(!active)return;if(result!=null){thumbnails.put(value.id,result);if(entry!=null&&entry.id.equals(value.id))mini.setImageBitmap(result);}});});}catch(java.util.concurrent.RejectedExecutionException ignored){pendingThumbnails.remove(value.id);}
        }
        @Override protected void onMeasure(int ws,int hs){int w=MeasureSpec.getSize(ws),h=dp(Math.max(44,(int)(getResources().getConfiguration().fontScale*34)));mini.measure(exact(dp(64)),exact(h-dp(6)));count.measure(exact(dp(32)),exact(h));name.measure(exact(Math.max(0,w-dp(110))),exact(h));setMeasuredDimension(w,h);}
        @Override protected void onLayout(boolean c,int l,int t,int r,int b){mini.layout(dp(4),dp(3),dp(68),getHeight()-dp(3));name.layout(dp(74),0,getWidth()-dp(36),getHeight());count.layout(getWidth()-dp(34),0,getWidth()-dp(4),getHeight());}
        private int exact(int n){return MeasureSpec.makeMeasureSpec(Math.max(0,n),MeasureSpec.EXACTLY);}
        @Override public void onInitializeAccessibilityNodeInfo(android.view.accessibility.AccessibilityNodeInfo info){super.onInitializeAccessibilityNodeInfo(info);info.setClassName(Button.class.getName());info.setSelected(isSelected());}
    }

    private AdapterView.OnItemSelectedListener selection(Runnable action) {
        return new AdapterView.OnItemSelectedListener() { public void onItemSelected(AdapterView<?> parent, View view, int position, long id) { action.run(); } public void onNothingSelected(AdapterView<?> parent) { } };
    }
    private Spinner spinner(String[] values) {
        Spinner spinner = new Spinner(getContext());
        ArrayAdapter<String> adapter = new ArrayAdapter<String>(getContext(), android.R.layout.simple_spinner_item, values) {
            @Override public View getView(int position, View view, ViewGroup parent) {
                TextView text = (TextView) super.getView(position, view, parent); text.setText(GameLanguage.text(values[position]));text.setTag("wt-heading");text.setTypeface(face);text.setTextSize(12); text.setTextColor(TowersTheme.TEXT);
                text.setSingleLine(true); text.setEllipsize(android.text.TextUtils.TruncateAt.END); text.setGravity(Gravity.CENTER_VERTICAL);
                text.setPadding(dp(8), dp(3), dp(4), dp(3)); return text;
            }
            @Override public View getDropDownView(int position, View view, ViewGroup parent) {
                TextView text = (TextView) super.getDropDownView(position, view, parent); text.setText(GameLanguage.text(values[position]));text.setTextColor(TowersTheme.TEXT); text.setBackgroundColor(TowersTheme.CONTROL); text.setMinHeight(dp(48)); text.setGravity(Gravity.CENTER_VERTICAL); text.setPadding(dp(12), dp(8), dp(12), dp(8)); return text;
            }
        };
        adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item); spinner.setAdapter(adapter);
        spinner.setBackground(compactPlate(false));spinner.setPadding(0,0,0,0); return spinner;
    }
    private Button button(String label, boolean primary) {
        Button button = new Button(getContext()); button.setText(GameLanguage.text(label)); button.setTypeface(face); button.setTextSize(13); button.setAllCaps(false);
        button.setMinWidth(0); button.setMinimumWidth(0); button.setMinimumHeight(0); button.setMinHeight(0); button.setPadding(dp(12), 0, dp(12), 0);
        button.setTextColor(TowersTheme.buttonText(primary)); button.setBackground(new RippleDrawable(ColorStateList.valueOf(primary ? TowersTheme.PRIMARY_RIPPLE : TowersTheme.RIPPLE), TowersTheme.control(getContext(), primary ? TowersTheme.PRIMARY : TowersTheme.CONTROL, 4), null)); return button;
    }
    private TextView text(String label, float size, int color) { TextView text = new TextView(getContext());text.setTypeface(WarTable.regular(getContext())); text.setText(GameLanguage.text(label)); text.setTextSize(size); text.setTextColor(color); text.setGravity(Gravity.CENTER_VERTICAL); return text; }
    private LinearLayout row() { LinearLayout layout = new LinearLayout(getContext()); layout.setOrientation(LinearLayout.HORIZONTAL); layout.setGravity(Gravity.CENTER_VERTICAL); return layout; }
    private LinearLayout column() { LinearLayout layout = new LinearLayout(getContext()); layout.setOrientation(LinearLayout.VERTICAL); return layout; }
    private LinearLayout.LayoutParams weighted(float weight, int height, int left) { LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(0, height, weight); params.leftMargin = dp(left); return params; }
    private int dp(float value) { return Math.round(value * getResources().getDisplayMetrics().density); }
    private static String message(Exception error) { return error.getMessage() == null ? "Could not load this map. Please retry." : error.getMessage(); }
    private void hideKeyboard() { InputMethodManager input = (InputMethodManager) getContext().getSystemService(Context.INPUT_METHOD_SERVICE); if (input != null) input.hideSoftInputFromWindow(getWindowToken(), 0); clearFocus(); }
}
