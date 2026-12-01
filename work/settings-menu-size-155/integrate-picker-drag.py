from pathlib import Path
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
p=R/'app/src/main/assets/warzone/ui/unit-previews.js';s=p.read_text();assert 'function attachPickerDrag'not in s
fn=(Q/'picker-drag.js').read_text();anchor='  // Both tiered games retain';assert anchor in s
s=s.replace(anchor,'  // Scroll full-height cards without turning a drag into a selection.\n'+''.join('  '+line+'\n'for line in fn.splitlines())+anchor)
s=s.replace("wrap.className='wt-tier-grid-wrap';","attachPickerDrag(list);\n    wrap.className='wt-tier-grid-wrap';")
p.write_text(s,encoding='utf-8')
for n in ['match-apk.py','installed.py']:
    p=Q/n;p.write_text(p.read_text().replace('BUILD-r7','BUILD-r9'))
print('Integrated the physically verified tier-picker pointer handler')
