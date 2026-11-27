import check96 as q,json
p=q.OUT/'probe/ad-rules-probe-signed.apk'
print(q.adb('install','-r',str(p),timeout=35).decode())
r=q.adb('shell','am','instrument','-w','com.rbabbit.adrulesprobe09996/.AdRulesProbe',timeout=35).decode();print(r);(q.OUT/'rules.txt').write_text(r);assert '"passed":true' in r
print(q.adb('uninstall','com.rbabbit.adrulesprobe09996').decode())
q.home();q.ui.tap('FFA');q.ui.wait('START FFA');q.ui.tap('MAPS');q.ui.wait('Search maps');print([x for x in q.ui.labels() if 'ad' in str(x).lower()]);q.ui.tap('WATCH AD TO PLAY TODAY');q.shot('ad-first-open');print(q.ui.labels())
