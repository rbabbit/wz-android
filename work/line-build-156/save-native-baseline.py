import qa,json
for name,code in [('baseline-native-model-rects','JSON.parse(Module.FS.readFile("/data/mp/multiplay/script/rules/structure-model-clearance-154.json",{encoding:"utf8"}))'),('baseline-native-script','Module.FS.readFile("/data/mp/tests/ffa-commands.js",{encoding:"utf8"})')]:
 v=qa.evaluate(code);(qa.Q/(name+('.js'if isinstance(v,str)else'.json'))).write_text(v if isinstance(v,str)else json.dumps(v,indent=2))
print('Saved actual native geometry and running unpatched EMAG queue script')
