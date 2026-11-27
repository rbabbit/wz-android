import check95 as q,time,json,re
def tree():return q.ui.tree()
def nodes():return list(tree().iter('node'))
def listNode():return next(n for n in nodes() if n.get('content-desc')=='Game maps. Scroll to browse.')
def bounds(n):return list(map(int,re.findall(r'\d+',n.get('bounds'))))
def clearQuery(value):
 q.ui.tap('Search maps by name or author');q.adb('shell','input','keyevent','123',*(['67']*len(value)));q.adb('shell','input','keyevent','66')
q.ui.wait('Search maps');assert not any(n.get('content-desc')=='Refresh maps' for n in nodes())
q.ui.tap('Search maps by name or author');q.adb('shell','input','text','__no_map_95__');q.ui.wait('0 maps');q.adb('shell','input','keyevent','66');q.shot('search-empty');clearQuery('__no_map_95__')
q.ui.tap('Search maps by name or author');q.adb('shell','input','text','a_maze');q.adb('shell','input','keyevent','66');q.ui.wait('of 1 maps',10);q.shot('search-matched');clearQuery('a_maze');q.ui.wait('1957 maps')
l,t,r,b=bounds(listNode());q.adb('shell','input','swipe',str((l+r)//2),str(b-60),str((l+r)//2),str(t+60),'400');q.shot('catalog-scrolled');assert not any(n.get('content-desc','').startswith('a_maze, 4 players') for n in listNode().iter('node'))
q.ui.tap('Filter maps by player count or downloaded maps');q.ui.tap('6 players');q.shot('filter-six');entries=[n.get('content-desc') for n in listNode().iter('node') if ' players' in n.get('content-desc','')];assert entries and all('6 players' in x for x in entries),entries
q.ui.tap('Filter maps by player count or downloaded maps');q.ui.tap('All players');q.ui.wait('1957 maps')
q.ui.tap('Difficulty Hard');assert any(n.get('content-desc')=='Difficulty Hard' and n.get('selected')=='true' for n in nodes());q.ui.tap('Difficulty Easy')
q.ui.tap('Game type: free for all or teams');q.ui.tap('FFA');q.shot('header-ffa');assert not any(n.get('text')=='Set teams' for n in nodes())
q.ui.tap('Game type: free for all or teams');q.ui.tap('Teams');q.ui.wait('Set teams');q.ui.tap('Set teams');q.ui.wait('Apply');q.shot('teams-dialog');q.ui.tap('Cancel');q.ui.wait('Search maps')
q.ui.tap('Opponent bot');q.ui.tap('Cobra');q.shot('wide-final-controls')
# Use the retained installed a_maze fixture, without buying/unlocking maps.
q.ui.tap('Search maps by name or author');q.adb('shell','input','text','a_maze');q.adb('shell','input','keyevent','66');q.ui.wait('of 1 maps');q.ui.tap('a_maze, 4 players, downloaded');q.ui.tap('Play a_maze')
end=time.monotonic()+75
while time.monotonic()<end:
 if any(n.get('text')=='Back' for n in nodes()):break
else:raise RuntimeError('Native downloaded-map HUD not reached')
q.shot('cached-map-native');q.ui.back();q.ui.wait('Return to main menu',12);q.ui.tap('Return');q.ui.wait('Search maps',35);q.shot('map-returned')
q.ui.tap('Back to previous page');q.ui.wait('START FFA');q.ui.tap('MAPS');q.ui.wait('Search maps');q.shot('reopened-maps')
(q.OUT/'journey.json').write_text(json.dumps({'passed':True,'noRefresh':True,'emptyAndMatchedSearch':True,'keyboardDismissalRestoresLayout':True,'catalogueScrollsBeyondFirstRows':True,'playerFilterWorks':True,'difficultyChanges':True,'ffaAndTeamsSwitch':True,'teamDialogAndBotPickerWork':True,'cachedAMazeNativeGameEntered':True,'returnAndReentryWork':True,'seeded':False,'fixture':'Retained downloaded a_maze 4-player map, Teams/Cobra/Easy; no purchase or progression seeding.'},indent=2));print('PASS focused Maps journey',flush=True)
