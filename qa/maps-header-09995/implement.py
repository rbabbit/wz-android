from pathlib import Path
p=Path('app/src/main/java/com/rbabbit/blocknight/warzone/MapsSetupView.java');s=p.read_text()
s=s.replace('private int pageSize = 12;','private final android.util.LruCache<String, Bitmap> thumbnails = new android.util.LruCache<>(48);\n    private final java.util.Set<String> pendingThumbnails = new java.util.HashSet<>();\n    private final java.util.concurrent.ThreadPoolExecutor thumbnailWorker = new java.util.concurrent.ThreadPoolExecutor(2,2,0L,java.util.concurrent.TimeUnit.MILLISECONDS,new java.util.concurrent.ArrayBlockingQueue<>(24));\n    private static final Object[] PREVIEW_LOCKS = previewLocks();\n    private final Button[] difficultyChoices = new Button[3];\n    private android.widget.BaseAdapter mapAdapter;')
s=s.replace('private final LinearLayout shell, body, listPanel, details;\n    private final MapGrid rows;\n    private final SettingsRow settings;','private final android.widget.ListView rows;')
s=s.replace('private final Button play, previous, next, teamButton;\n    private final ImageButton refresh;','private final Button play, teamButton;')
s=s.replace('    private int firstMapIndex;\n','')
a=s.index('    MapsSetupView(Context context,');b=s.index('    private void refresh()',a)
s=s[:a]+'''    MapsSetupView(Context context, MapsStore store, Actions actions) {
        super(context); this.store=store;this.actions=actions;
        preferences=context.getSharedPreferences("maps-setup",Context.MODE_PRIVATE);face=WarTable.face(context);
        WarTable.install(this);setClickable(true);
        Button back=button("BACK",false);back.setOnClickListener(v->{hideKeyboard();actions.back();});
        Button saves=button("SAVES",false);saves.setContentDescription("Open FFA and Maps saved games");
        saves.setOnClickListener(v->{hideKeyboard();actions.saves();});
        search=new EditText(context);search.setTextSize(12);search.setSingleLine(true);search.setTextColor(TowersTheme.TEXT);
        search.setHintTextColor(TowersTheme.SECONDARY);search.setHint("Search maps");search.setContentDescription("Search maps by name or author");
        search.setImeOptions(android.view.inputmethod.EditorInfo.IME_ACTION_DONE|android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI|android.view.inputmethod.EditorInfo.IME_FLAG_NO_FULLSCREEN);
        search.setPadding(dp(8),0,dp(8),0);search.setBackground(compactPlate(false));
        search.setOnEditorActionListener((v,id,event)->{hideKeyboard();search.clearFocus();return true;});
        sizes=spinner(new String[]{"All players","2 players","3 players","4 players","5 players","6 players","7 players","8 players","9 players","10 players","Downloaded"});
        sizes.setContentDescription("Filter maps by player count or downloaded maps");
        pageLabel=text("",11,TowersTheme.SECONDARY);pageLabel.setTypeface(WarTable.body(context));pageLabel.setSingleLine(true);
        status=text("",11,TowersTheme.SECONDARY);status.setMaxLines(2);status.setVisibility(GONE);status.setAccessibilityLiveRegion(ACCESSIBILITY_LIVE_REGION_POLITE);
        rows=new android.widget.ListView(context);rows.setContentDescription("Game maps. Scroll to browse.");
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
            public void onScroll(android.widget.AbsListView v,int first,int visible,int total){pageLabel.setText(total==0?"0 maps":(first+1)+"–"+Math.min(first+visible,total)+" of "+total+" maps");}
        });
        mapName=text("Choose a map",23,TowersTheme.TEXT);mapName.setTag("wt-heading");mapName.setTypeface(face);mapName.setSingleLine(true);mapName.setEllipsize(android.text.TextUtils.TruncateAt.END);
        mapFacts=text("",10,TowersTheme.SECONDARY);mapFacts.setMaxLines(2);
        mapCredits=text("",10,TowersTheme.SECONDARY);mapCredits.setGravity(Gravity.CENTER);mapCredits.setMaxLines(2);
        opponentFacts=text("",10,TowersTheme.SECONDARY);opponentFacts.setSingleLine(true);opponentFacts.setEllipsize(android.text.TextUtils.TruncateAt.END);
        preview=new ImageView(context);preview.setScaleType(ImageView.ScaleType.FIT_CENTER);preview.setContentDescription("Selected map preview");
        gameType=spinner(new String[]{"FFA","Teams"});gameType.setContentDescription("Game type: free for all or teams");
        teamButton=button("Set teams",false);teamButton.setVisibility(GONE);teamButton.setOnClickListener(v->openTeamSetup());
        gameType.setOnItemSelectedListener(selection(()->{if(syncingGameType||selected==null||busy)return;teamButton.setVisibility(gameType.getSelectedItemPosition()==1?VISIBLE:GONE);saveTeamSetup();updateSelectedFacts();}));
        String[] names=new String[MapsBotCatalog.ALL.size()];for(int i=0;i<names.length;i++)names[i]=MapsBotCatalog.ALL.get(i).name;
        bot=spinner(names);bot.setContentDescription("Opponent bot");String preferred=preferences.getString("bot","cobra");
        for(int i=0;i<names.length;i++)if(MapsBotCatalog.ALL.get(i).id.equals(preferred))bot.setSelection(i);
        difficulty=spinner(new String[]{"Easy","Medium","Hard"});difficulty.setContentDescription("Bot difficulty");
        String level=preferences.getString("difficulty","easy");difficulty.setSelection("hard".equals(level)?2:"medium".equals(level)?1:0);
        for(int i=0;i<3;i++){final int choice=i;difficultyChoices[i]=button(new String[]{"Easy","Medium","Hard"}[i],false);difficultyChoices[i].setContentDescription("Difficulty "+difficultyChoices[i].getText());difficultyChoices[i].setOnClickListener(v->{difficulty.setSelection(choice);updateDifficultyChoices();updateSelectedFacts();});}
        bot.setOnItemSelectedListener(selection(this::updateSelectedFacts));
        difficulty.setOnItemSelectedListener(selection(()->{updateDifficultyChoices();updateSelectedFacts();}));
        play=button("DOWNLOAD & PLAY",true);play.setEnabled(false);play.setOnClickListener(v->downloadAndPlay());bestTime=MapMenu.timeLabel(context);
        WarTableScene scene=new WarTableScene(context);scene.chrome("SELECT GAME MAP",back);scene.heightLimit(0);
        scene.page(new BrowserPage(saves));addView(scene,new LayoutParams(-1,-1));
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

''' + s[b:]
s=s.replace('        refresh.setEnabled(false); showStatus(', '        showStatus(')
s=s.replace('catalogue = result; refresh.setEnabled(!busy); filter();','catalogue = result; filter();')
s=s.replace('if (!active) return; refresh.setEnabled(!busy); if (!busy)', 'if (!active) return; if (!busy)')
s=s.replace('filtered = list; firstMapIndex = Math.min(firstMapIndex, Math.max(0, filtered.size() - 1));','filtered = list;')
s=s.replace('        renderRows();\n    }\n\n    private void renderRows()', '        renderRows();\n        if(selected!=null)for(int i=0;i<filtered.size();i++)if(filtered.get(i).id.equals(selected.id)){rows.setSelection(i);break;}\n    }\n\n    private void renderRows()',1)
a=s.index('    private void renderRows()');b=s.index('    private void showStatus',a)
s=s[:a]+'''    private void renderRows(){if(mapAdapter!=null)mapAdapter.notifyDataSetChanged();if(filtered.isEmpty())pageLabel.setText("0 maps");}

'''+s[b:]
s=s.replace('byte[] bytes = store.preview(entry); Bitmap image = BitmapFactory.decodeByteArray(bytes, 0, bytes.length);','Bitmap image = previewBitmap(entry);')
s=s.replace('preview.setImageBitmap(WarTable.mapPreview(image))','preview.setImageBitmap(image)')
s=s.replace('bot.setEnabled(!value); difficulty.setEnabled(!value); refresh.setEnabled(!value); renderRows();','bot.setEnabled(!value); difficulty.setEnabled(!value); updateDifficultyChoices(); renderRows();')
s=s.replace('shell.setFocusableInTouchMode(true); shell.requestFocus();','setFocusableInTouchMode(true); requestFocus();')
s=s.replace('worker.shutdownNow(); previews.shutdownNow(); hideKeyboard();','worker.shutdownNow(); previews.shutdownNow(); thumbnailWorker.shutdownNow(); hideKeyboard();')
a=s.index('    @Override protected void onSizeChanged(');b=s.index('    private AdapterView.OnItemSelectedListener',a)
s=s[:a]+'''    /** Layout is measured from actual available pixels; the header never inherits 48dp body fields. */
    private final class BrowserPage extends ViewGroup {
        final LinearLayout leftHeader=row(),rightHeader=row(),leftPane=column(),rightPane=column();
        final TextView typeLabel=text("Game type",12,TowersTheme.TEXT),levelLabel=text("Difficulty",12,TowersTheme.TEXT);
        final Button saves;int leftWidth,headerHeight;
        BrowserPage(Button saves){
            super(MapsSetupView.this.getContext());this.saves=saves;
            for(View v:new View[]{saves,search,sizes,gameType,bot,teamButton})if(v instanceof Button){Button b=(Button)v;b.setTextSize(12);b.setSingleLine(true);b.setPadding(dp(4),0,dp(4),0);b.setBackground(new RippleDrawable(ColorStateList.valueOf(TowersTheme.RIPPLE),compactPlate(false),null));}
            for(Button b:difficultyChoices){b.setTextSize(12);b.setSingleLine(true);b.setPadding(dp(3),0,dp(3),0);}
            typeLabel.setTypeface(face);levelLabel.setTypeface(face);typeLabel.setSingleLine(true);levelLabel.setSingleLine(true);
            leftHeader.addView(saves,new LinearLayout.LayoutParams(dp(54),dp(48)));
            leftHeader.addView(search,new LinearLayout.LayoutParams(0,dp(48),1));leftHeader.addView(sizes,new LinearLayout.LayoutParams(dp(104),dp(48)));
            rightHeader.setGravity(Gravity.END|Gravity.CENTER_VERTICAL);rightHeader.addView(typeLabel,new LinearLayout.LayoutParams(dp(62),-1));rightHeader.addView(gameType,new LinearLayout.LayoutParams(dp(80),dp(48)));
            rightHeader.addView(levelLabel,new LinearLayout.LayoutParams(dp(55),-1));for(Button b:difficultyChoices)rightHeader.addView(b,new LinearLayout.LayoutParams(dp(52),dp(48)));
            for(LinearLayout h:new LinearLayout[]{leftHeader,rightHeader}){for(int i=1;i<h.getChildCount();i++)((LinearLayout.LayoutParams)h.getChildAt(i).getLayoutParams()).leftMargin=dp(4);addView(h);}
            for(LinearLayout panel:new LinearLayout[]{leftPane,rightPane}){panel.setBackground(WarTable.paper(getContext()));panel.setPadding(dp(12),dp(10),dp(12),dp(10));addView(panel);}
            leftPane.addView(rows,new LinearLayout.LayoutParams(-1,0,1));leftPane.addView(pageLabel,new LinearLayout.LayoutParams(-1,dp(24)));leftPane.addView(status,new LinearLayout.LayoutParams(-1,-2));
            rightPane.addView(mapName,new LinearLayout.LayoutParams(-1,dp(30)));rightPane.addView(mapFacts,new LinearLayout.LayoutParams(-1,-2));
            LinearLayout.LayoutParams image=new LinearLayout.LayoutParams(-1,0,1);image.topMargin=dp(4);image.bottomMargin=dp(4);rightPane.addView(preview,image);
            rightPane.addView(mapCredits,new LinearLayout.LayoutParams(-1,-2));rightPane.addView(opponentFacts,new LinearLayout.LayoutParams(-1,dp(18)));
            LinearLayout options=row();TextView opponent=text("Opponent",11,TowersTheme.TEXT);opponent.setTypeface(face);options.addView(opponent,new LinearLayout.LayoutParams(dp(60),-1));options.addView(bot,new LinearLayout.LayoutParams(0,-1,1));options.addView(teamButton,new LinearLayout.LayoutParams(dp(86),-1));rightPane.addView(options,new LinearLayout.LayoutParams(-1,dp(32)));
            LinearLayout launch=row();bestTime.setTextSize(10);launch.addView(bestTime,new LinearLayout.LayoutParams(0,-1,1));play.setTextSize(15);play.setSingleLine(true);play.setAutoSizeTextTypeUniformWithConfiguration(10,15,1,android.util.TypedValue.COMPLEX_UNIT_SP);launch.addView(play,new LinearLayout.LayoutParams(0,-1,2));rightPane.addView(launch,new LinearLayout.LayoutParams(-1,dp(40)));
        }
        @Override protected void onMeasure(int ws,int hs){
            int w=MeasureSpec.getSize(ws),h=MeasureSpec.getSize(hs),gap=dp(12);leftWidth=Math.round((w-gap)*.43f);headerHeight=dp(48);
            boolean compact=w<dp(850);typeLabel.setVisibility(compact?GONE:VISIBLE);saves.getLayoutParams().width=dp(compact?48:54);sizes.getLayoutParams().width=dp(compact?88:104);gameType.getLayoutParams().width=dp(compact?64:80);levelLabel.getLayoutParams().width=dp(compact?48:55);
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
        MapTile(){super(MapsSetupView.this.getContext());setFocusable(false);setClickable(false);name.setTypeface(face);name.setSingleLine(true);name.setEllipsize(android.text.TextUtils.TruncateAt.END);count.setGravity(Gravity.END|Gravity.CENTER_VERTICAL);mini.setScaleType(ImageView.ScaleType.FIT_CENTER);for(View v:new View[]{mini,name,count}){v.setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO);addView(v);}setLayoutParams(new android.widget.AbsListView.LayoutParams(-1,dp(44)));}
        void bind(MapsStore.Entry value){entry=value;name.setText(value.name);count.setText(value.players+"p");boolean on=selected!=null&&selected.id.equals(value.id);setSelected(on);setBackground(WarTable.row(getContext(),on));setContentDescription(value.name+", "+value.players+" players"+(store.isInstalled(value)?", downloaded":""));Bitmap image=thumbnails.get(value.id);mini.setImageBitmap(image);
            if(image==null&&active&&pendingThumbnails.add(value.id))try{thumbnailWorker.execute(()->{Bitmap loaded=null;try{loaded=previewBitmap(value);}catch(Exception ignored){}final Bitmap result=loaded;post(()->{pendingThumbnails.remove(value.id);if(!active)return;if(result!=null){thumbnails.put(value.id,result);if(entry!=null&&entry.id.equals(value.id))mini.setImageBitmap(result);}});});}catch(java.util.concurrent.RejectedExecutionException ignored){pendingThumbnails.remove(value.id);}
        }
        @Override protected void onMeasure(int ws,int hs){int w=MeasureSpec.getSize(ws),h=dp(Math.max(44,(int)(getResources().getConfiguration().fontScale*34)));mini.measure(exact(dp(64)),exact(h-dp(6)));count.measure(exact(dp(32)),exact(h));name.measure(exact(Math.max(0,w-dp(110))),exact(h));setMeasuredDimension(w,h);}
        @Override protected void onLayout(boolean c,int l,int t,int r,int b){mini.layout(dp(4),dp(3),dp(68),getHeight()-dp(3));name.layout(dp(74),0,getWidth()-dp(36),getHeight());count.layout(getWidth()-dp(34),0,getWidth()-dp(4),getHeight());}
        private int exact(int n){return MeasureSpec.makeMeasureSpec(Math.max(0,n),MeasureSpec.EXACTLY);}
        @Override public void onInitializeAccessibilityNodeInfo(android.view.accessibility.AccessibilityNodeInfo info){super.onInitializeAccessibilityNodeInfo(info);info.setClassName(Button.class.getName());info.setSelected(isSelected());}
    }

'''+s[b:]
s=s.replace('text.setTextSize(14); text.setTextColor','text.setTextSize(12); text.setTextColor')
s=s.replace('spinner.setBackground(TowersTheme.control(getContext(), TowersTheme.CONTROL, 4));','spinner.setBackground(compactPlate(false));')
s=s.replace('MapMenu.timeLabel(context);','MapMenu.timeLabel(context);')
assert 'firstMapIndex' not in s and 'refresh.set' not in s
p.write_text(s)
g=Path('app/build.gradle.kts');g.write_text(g.read_text().replace('95_000_194','95_000_195').replace('"0.99.94"','"0.99.95"'))
print('Implemented isolated Maps compact browser layout')
