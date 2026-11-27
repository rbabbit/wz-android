from intro111 import *
ui.tap('Cancel');wait(lambda s:s['campaign']['worldSafe'])
truck=e("JSON.stringify(document.getElementById('warzone-game-frame').contentWindow.__warzoneCommands.report().snapshot.trucks.find(t=>t.id===160005))")
check('Native movement completed at target',truck['x']==12 and truck['y']==50 and truck['order']==0,truck)
data=json.loads((Q/'native-movement.json').read_text());data['completed']=truck;(Q/'native-movement.json').write_text(json.dumps(data,indent=2))
for key,page in [('queue','queue'),('players','players')]:
 menu();tap('#cw-sectors [data-cw='+key+']');wait(lambda s:s['panels']['page']==page);check('Final APK '+key+' menu action',True);tap('#wt-command-pages .cw-panelclose');wait(lambda s:not s['panels']['page'])
menu();tap('#cw-sectors [data-cw=music]');ui.wait('Close music menu');check('Final APK music menu action',True);ui.tap('Close music menu')
menu();tap('#cw-sectors [data-cw=help]');wait(lambda s:s['help']);ui.tap('Close HELP & CONTROLS');wait(lambda s:not s['help']);check('Final APK help menu action and close',True)
ui.back();ui.wait('Return to main menu?');ui.tap('Return');time.sleep(.3)
s=intro()
if not s.get('present'):ui.tap('Campaign')
a=wait_intro(lambda s:s.get('playing')==True);check('Narration auto-starts after Campaign navigation',True,a);shot('delivery-setup-compact-top')
print('Watching natural narration completion while packaging notes are prepared.',flush=True)
end=time.time()+40
while time.time()<end:
 s=intro()
 if not s.get('playerPresent'):break
 time.sleep(.6)
check('Narration completes and releases without looping',not s.get('playerPresent') and s.get('introPlayed') and not s.get('introCancelled'),s)
(Q/'narration-completion.json').write_text(json.dumps({'started':a,'completed':s},indent=2))
# All headings and the last line remain reachable in the native compact panel.
seen=[]
for i in range(12):
 labels=ui.labels();seen.extend(a for a,b,c in labels if a)
 if any('Good luck, Commander.' in a for a,b,c in labels):break
 nodes=[n for n in ui.tree().iter('node') if n.get('scrollable')=='true' and n.get('class')=='android.widget.ScrollView'];assert nodes
 x1,y1,x2,y2=map(int,re.findall(r'\d+',nodes[-1].get('bounds')));ui.adb('shell','input','swipe',str((x1+x2)//2),str(y2-25),str((x1+x2)//2),str(y1+20),'250')
else:raise RuntimeError('Compact narrative bottom unreachable')
check('Compact narrative scrolls to final line',any('Good luck, Commander.' in t for t in seen));shot('delivery-setup-compact-bottom')
# Leave the owned fixture in its prepared wide configuration.
ui.adb('shell','wm','size','2400x1080')
print('All remaining delivery checks complete.',flush=True)
