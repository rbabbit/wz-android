import check93 as q,json
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab')
print(q.adb('install','-r',str(q.OUT/'probe/voice-probe-signed.apk'),timeout=30).decode(),flush=True)
output=q.adb('shell','am','instrument','-w','-r','com.rbabbit.mazevoiceprobe09993/com.rbabbit.mazevoiceprobe09993.VoiceProbe',timeout=150).decode();(q.OUT/'probe-result.txt').write_text(output)
line=next(s[len('INSTRUMENTATION_RESULT: report='):] for s in output.splitlines() if s.startswith('INSTRUMENTATION_RESULT: report='));report=json.loads(line);(q.OUT/'probe-result.json').write_text(json.dumps(report,indent=2));print({k:v for k,v in report.items() if k!='nativePreparedClips'},'clips',len(report.get('nativePreparedClips',[])),flush=True)
assert report['passed'],output
q.adb('uninstall','com.rbabbit.mazevoiceprobe09993');print('Removed standalone test helper',flush=True)
