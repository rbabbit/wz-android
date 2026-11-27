from pathlib import Path
import urllib.request
P=Path('app/src/main/assets/warzone/ui/icons')
for name,source in {'factory':'factory','menu':'list','users':'users-three','sign-out':'sign-out','demolish':'hammer','fast-forward':'fast-forward','play':'play'}.items():
 if (P/(name+'.svg')).exists():continue
 url='https://raw.githubusercontent.com/phosphor-icons/core/main/assets/regular/'+source+'.svg'
 data=urllib.request.urlopen(url,timeout=15).read();assert b'<svg' in data and b'<script' not in data;(P/(name+'.svg')).write_bytes(data)
p=Path('app/src/main/java/com/rbabbit/blocknight/warzone/BattleControls.java');s=p.read_text().replace('optional = new String(input.readAllBytes(), StandardCharsets.UTF_8);','ByteArrayOutputStream out = new ByteArrayOutputStream();\n        byte[] chunk = new byte[4096];\n        for (int count; (count = input.read(chunk)) != -1;) out.write(chunk, 0, count);\n        optional = new String(out.toByteArray(), StandardCharsets.UTF_8);');p.write_text(s)
print('Scoped style and existing-library icons ready')
