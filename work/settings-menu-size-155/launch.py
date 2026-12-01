import routes,qa,sys,json,re,time
mode=sys.argv[1]
paths={'ffa':['FFA','START FFA'],'challenge':['FFA','CHALLENGE','PLAY CHALLENGE'],'survival':['Towers','PLAY SURVIVAL','PLAY SURVIVAL'],'quick':['Quick Game','PLAY LEVEL 1'],'maze':['Maze Escort','CONTINUE'],'campaign':['Campaign','NEW CAMPAIGN'],'towers':['Towers','PLAY']}
if mode in ['quick','crystal']:
 routes.home();routes.tap('Quick Game' if mode=='quick' else 'Towers')
 end=time.monotonic()+20
 while time.monotonic()<end:
  candidates=[x for x in routes.labels() if re.match(r'^(?:PLAY|REPLAY) LEVEL \d+$',x)] if mode=='quick' else [x for x in routes.labels()if x.startswith('REWARDS ')]
  if candidates:break
  time.sleep(.2)
 if not candidates:raise RuntimeError('Visible mode action not available')
 routes.tap(candidates[-1])
 if mode=='crystal':routes.tap('CRYSTAL SKIRMISH')
 qa.wait('!!window.__warzoneCommands?.report()?.snapshot||!!window.QuickTowers?.report()?.snapshot',240)
else:routes.launch(paths[mode])
print(mode+' native world available',flush=True)
