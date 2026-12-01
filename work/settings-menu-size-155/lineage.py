from pathlib import Path
import zipfile,json,hashlib
Q=Path(__file__).resolve().parent;a=json.loads((Q/'BUILD-r7.json').read_text());b=json.loads((Q/'BUILD-r9.json').read_text())
with zipfile.ZipFile(a['candidate'])as old,zipfile.ZipFile(b['candidate'])as new:
    changed={n for n in new.namelist()if not n.startswith('META-INF/')and (new.getinfo(n).CRC!=old.getinfo(n).CRC or new.getinfo(n).file_size!=old.getinfo(n).file_size)}
    assert changed=={'assets/warzone/ui/unit-previews.js'},changed
    before=old.read('assets/warzone/ui/unit-previews.js').decode().replace('\r\n','\n');after=new.read('assets/warzone/ui/unit-previews.js').decode().replace('\r\n','\n')
    insertion='  // Scroll full-height cards without turning a drag into a selection.\n'+''.join('  '+line+'\n'for line in (Q/'picker-drag.js').read_text().splitlines())
    restored=after.replace(insertion,'').replace('    attachPickerDrag(list);\n','');assert restored==before
    dex=[n for n in new.namelist()if n.endswith('.dex')];assert all(old.read(n)==new.read(n)for n in dex)
(Q/'FINAL-LINEAGE.json').write_text(json.dumps({'finalCandidate':b['sha256'],'priorCandidate':a['sha256'],'changedEntries':sorted(changed),'onlyChangeIsTierPickerDrag':True,'allJavaDexIdentical':True,'settingsAndBridgeIdentical':True,'commonBuildSizingRenderingAndNativeScrollIdentical':True,'nativeGameEnginesUnchanged':True},indent=2));print('PASS r9 lineage: only tier-picker drag changed; Java/Settings/common Build/engines identical to r7')
