"""Freeze the approved compact hub as a self-contained production static tree.

No network, APK/game archives, backend, private Stats or publication operations.
Baseline and compact-preview remain unchanged. Existing outputs are preserved.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import html
import importlib.util
import json
from pathlib import Path
import re
import shutil
import sys

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
COMPACT = SITE / 'compact-preview'
BASE = SITE / 'stage3/candidate/public'
DATA = ('maps', 'equipment', 'map-links', 'activity-art', 'released-client', 'release')
MP = re.compile(r'multiplayer|(?:^|[/_.-])mp(?:[/_.-]|$)', re.I)
IMAGE = re.compile(r'\.(?:webp|png|jpe?g|gif|avif|svg)$', re.I)
SHELL_FILES = ('hub.css', 'layout.css', 'polish.css', 'hub.js', 'catalogs.js', 'activity.js', 'map_activity.js')


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def denied_image(value):
    return isinstance(value, str) and value.startswith('/assets/') and IMAGE.search(value) and MP.search(value)


def public_data(value):
    if isinstance(value, list):
        return [public_data(item) for item in value]
    if isinstance(value, dict):
        result = {key:public_data(item) for key, item in value.items()}
        if isinstance(result.get('preview'), dict) and result['preview'].get('path') is None:
            result['preview'] = None
        return result
    return None if denied_image(value) else value


def shell(template, canonical, route):
    return template.replace('</head>', '<link rel="canonical" href="https://wz2100.uk'+html.escape(canonical, quote=True)+'">\n'
        '<meta name="warzone-initial-route" content="'+html.escape(route, quote=True)+'">\n</head>')


def record_document(source):
    # The compact renderer parses exact catalog sections. Direct source links
    # remain readable without loading the former site shell or any telemetry UI.
    text = re.sub(r'<script\b[^>]*>.*?</script>', '', source, flags=re.I|re.S)
    text = re.sub(r'<link\b(?=[^>]*\brel=["\']stylesheet["\'])[^>]*>', '', text, flags=re.I)
    text = re.sub(r'<(?:video|audio|iframe)\b[^>]*>.*?</(?:video|audio|iframe)>', '', text, flags=re.I|re.S)
    def picture(match):
        tag = match.group(0)
        return '' if MP.search(tag) else tag
    text = re.sub(r'<img\b[^>]*>', picture, text, flags=re.I)
    text = re.sub(r'<header\b.*?</header>|<footer\b.*?</footer>', '', text, flags=re.I|re.S)
    text = text.replace('</head>', '<link rel="stylesheet" href="/records.css"></head>')
    text = text.replace('<body>', '<body><p class="record-return"><a href="/#/sources">Back to the compact hub</a></p>', 1)
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=HERE/'candidate')
    args = parser.parse_args()
    target = args.output.resolve()
    if target.exists():
        raise ValueError('Preserve the existing candidate; select a fresh --output directory')
    if not target.is_relative_to(HERE.resolve()):
        raise ValueError('Output must stay inside compact-production')
    public = target/'public'
    public.mkdir(parents=True)
    for name in SHELL_FILES:
        shutil.copy2(COMPACT/'public'/name, public/name)
    template = (COMPACT/'public/index.html').read_text(encoding='utf-8')
    template = re.sub(r'\s*<meta name="robots" content="noindex,nofollow">', '', template)
    template = template.replace('<span class="preview-label">LOCAL PREVIEW</span>', '')
    template = template.replace('<span>Live site unchanged</span>', '').replace('← Back', 'Back')
    script = (public/'hub.js').read_text(encoding='utf-8')
    script = script.replace("'crystal-skirmish']);", "'crystal-skirmish','duel','multiplayer']);", 1)
    script = script.replace("data.modes.map(m=>m.id)", "data.homeModeIds")
    script = script.replace('The local game library could not load.', 'The game library could not load.')
    script = script.replace('the vetted local library', 'the vetted game library')
    script = script.replace("return url.startsWith('/records/')?'https://wz2100.uk/'+url.slice('/records/'.length):url;", "return url;")
    initial = """// Canonical document URLs and hash routes open the same compact views.
const initialRoute=document.querySelector('meta[name="warzone-initial-route"]')?.content||'/';
if(!location.hash.startsWith('#/')){
  if(initialRoute==='/sources'&&/^#(?:media|map|mode)-/.test(location.hash))location.replace('/records/sources/'+location.hash);
  else history.replaceState(null,'',location.pathname+location.search+'#'+initialRoute+(location.search||''));
}
document.querySelector('.skip')?.addEventListener('click',event=>{event.preventDefault();document.getElementById('main').focus({preventScroll:true});});
async function publicReport(params,signal){
  const id=params.get('id');if(!/^[a-f0-9]{32}$/.test(id||''))throw Error('This public report link is unavailable.');
  const response=await fetch('/players/battle.json?'+new URLSearchParams({id}),{signal,credentials:'omit',headers:{Accept:'application/json'}});
  if(!response.ok)throw Error('This public report is unavailable.');
  const report=(await response.json()).battle;
  if(report?.id!==id||!['campaign','quick-towers','ffa','towers','maze-escort','challenge','maps','survival','crystal-skirmish','duel','multiplayer'].includes(report.mode)
    ||typeof report.map!=='string'||!report.map.trim()||report.map.length>160||/[a-f0-9]{64}|[a-f0-9]{8}-[a-f0-9-]{27,}/i.test(report.map))throw Error('This public report cannot be resolved safely.');
  if(signal.aborted)return;
  navigate('#/activity/'+report.mode+'?'+new URLSearchParams({map:report.map,report:id}));
}
"""
    script = script.replace("const host=document.getElementById('view')", initial+"\nconst host=document.getElementById('view')", 1)
    script = script.replace("else if(kind==='activity')await renderActivity", "else if(kind==='activity'&&parts[1]==='report')await publicReport(params,signal);else if(kind==='activity')await renderActivity", 1)
    (public/'hub.js').write_text(script, encoding='utf-8')
    adapter = module(COMPACT/'data_adapter.py', 'compact_production_adapter')
    hub = public_data(adapter.build_data())
    hub.pop('localReviewOnly', None)
    hub['homeModeIds'] = [mode['id'] for mode in hub['modes']]
    native_modes = {mode['id']:mode for mode in read(SITE/'stage2/modes.json')['modes']}
    catalog_maps = read(BASE/'data/maps.json')['maps']
    for key in ('duel', 'multiplayer'):
        native = native_modes[key]
        hub['modes'].append({'id':key, 'label':native['label'], 'summary':native['rules'][0],
            'rules':native['rules'], 'start':native['start'], 'image':None,
            'caption':'No gameplay image is presented for this mode.', 'version':None,
            'credit':None, 'license':None, 'imageKind':None, 'imageSourceUrl':None,
            'mapIds':[row['id'] for row in catalog_maps if key in row.get('modes',[])],
            'sourceUrl':'/records/sources/#mode-'+key})
    (public/'hub-data.json').write_text(json.dumps(hub,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    (public/'data').mkdir()
    for name in DATA:
        override = HERE/'release-overrides'/f'{name}.json'
        data = public_data(read(override if name == 'release' and override.is_file() else BASE/'data'/f'{name}.json'))
        if name == 'activity-art':
            data.get('byMode',{}).pop('multiplayer',None)
        (public/'data'/f'{name}.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    assets_copied, assets_omitted = 0, []
    for path in sorted((BASE/'assets').rglob('*')):
        if not path.is_file():
            continue
        relative = path.relative_to(BASE)
        if path.suffix.lower() in {'.mp4','.webm','.mov','.apk','.aab','.data','.wasm','.zip','.wz'} or MP.search(relative.as_posix()):
            assets_omitted.append(relative.as_posix())
            continue
        destination = public/relative
        destination.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(path,destination)
        assets_copied += 1
    for path in [*(BASE/'maps').glob('*/index.html'), *(BASE/'equipment').glob('*/index.html'),
                 *(BASE/name/'index.html' for name in ('sources','privacy','terms'))]:
        relative = path.relative_to(BASE)
        destination = public/'records'/relative
        destination.parent.mkdir(parents=True,exist_ok=True)
        notice = HERE/'release-overrides/sources-record.html'
        document = notice.read_text(encoding='utf-8') if relative.as_posix() == 'sources/index.html' and notice.is_file() else record_document(path.read_text(encoding='utf-8'))
        destination.write_text(document,encoding='utf-8')
    (public/'records.css').write_text('html{font:14px/1.45 Arial,sans-serif;color:#d6dedb;background:#101719}body{max-width:1100px;margin:auto;padding:14px}h1,h2,h3,h4,p,li,dt,dd,a,th,td,code{font-size:14px}a{color:#e5bb63}img{max-width:150px;max-height:100px;object-fit:contain}table{border-collapse:collapse;width:100%}td,th{padding:7px;text-align:left;border-bottom:1px solid #45504e;overflow-wrap:anywhere}.record-return{position:sticky;top:0;background:#101719;padding:8px}nav,button,.breadcrumb,.breadcrumbs{display:none}main,section,article{min-width:0}dd{margin-left:0}pre,code{white-space:pre-wrap;overflow-wrap:anywhere}',encoding='utf-8')
    routes = {'/':'/', '/modes/':'/modes', '/maps/':'/maps', '/equipment/':'/equipment',
              '/players/':'/activity', '/activity/':'/activity', '/download/':'/download',
              '/players/battle/':'/activity/report',
              '/sources/':'/sources', '/privacy/':'/privacy', '/terms/':'/terms', '/hub/':'/activity',
              '/campaign/':'/modes/campaign', '/ffa/':'/modes/ffa', '/towers/':'/modes/towers',
              '/multiplayer/':'/modes/multiplayer', '/guide/':'/equipment'}
    for mode in hub['modes']:
        routes['/modes/'+mode['id']+'/'] = '/modes/'+mode['id']
    for key in native_modes:
        routes['/players/modes/'+key+'/'] = '/activity/'+key
    for kind in ('maps','equipment'):
        for path in (BASE/kind).glob('*/index.html'):
            identifier = path.parent.name
            routes['/'+kind+'/'+identifier+'/'] = '/'+kind+'/'+identifier
    for canonical, route in sorted(routes.items()):
        destination = public/canonical.lstrip('/')/'index.html'
        destination.parent.mkdir(parents=True,exist_ok=True)
        destination.write_text(shell(template,canonical,route),encoding='utf-8')
    for name in ('robots.txt','sitemap.xml'):
        if (BASE/name).is_file():
            shutil.copy2(BASE/name,public/name)
    inventory = []
    for path in sorted(public.rglob('*')):
        if path.is_file():
            body = path.read_bytes()
            inventory.append({'path':path.relative_to(public).as_posix(),'bytes':len(body),'sha256':sha256(body).hexdigest()})
    inventory.sort(key=lambda row:row['path'])
    encoded = b''.join((row['path']+'\0'+str(row['bytes'])+'\0'+row['sha256']+'\n').encode() for row in inventory)
    report = {'schemaVersion':1, 'preparedAtUTC':datetime.now(timezone.utc).isoformat(),
        'candidateRoot':str(public), 'sourceRoot':str(COMPACT/'public'), 'baselineRoot':str(BASE),
        'treeSHA256':sha256(encoded).hexdigest(),'fileCount':len(inventory),'bytes':sum(row['bytes'] for row in inventory),
        'canonicalRoutes':len(routes),'catalogRecordDocuments':len(list((public/'records').rglob('*.html'))),
        'assetsCopied':assets_copied,'assetsOmitted':assets_omitted,'homeModeIds':hub['homeModeIds'],
        'supportedModeRecords':[mode['id'] for mode in hub['modes']], 'downloadVersion':hub['release']['versionName'],
        'downloadSHA256':hub['release']['sha256'], 'noPublication':True,'noBackendChanges':True,
        'noQADataCopied':True,'noAPKOrGameArchiveCopied':True,'files':inventory}
    (target/'manifest.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({key:value for key,value in report.items() if key!='files'},indent=2))


if __name__ == '__main__':
    sys.dont_write_bytecode = True
    main()
