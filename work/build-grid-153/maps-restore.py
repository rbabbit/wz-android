import qa,json
p=qa.Q/'MAPS-ACCESS.json'
if p.exists():
 state=json.loads(p.read_text())
 if state.get('adAccessFixture')and not state.get('restored'):
  qa.h['route']('home')
  result=qa.h['route']('restore-maps');assert'probeError'not in result,result
  state['restored']=True;p.write_text(json.dumps(state,indent=2));print('Original Maps daily-access preference restored',flush=True)
