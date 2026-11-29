from pathlib import Path
import subprocess,hashlib,json,os,re,uuid,zipfile
R=Path.cwd();Q=R/'work/publication-132'
def git(*args,input=None,env=None):
 p=subprocess.run(['git',*args],input=input,capture_output=True,env=env)
 if p.returncode:raise RuntimeError(p.stderr.decode(errors='replace')[-1800:])
 return p.stdout
parent=git('ls-remote','origin','refs/heads/main').decode().split()[0]
assert parent=='d29778ead4e49010084d474252fb145c0eea49fd','Review any concurrent source update'
names=set()
for version,marker in [('131','SIMPLE-BUILD-131-SOURCE-MANIFEST.json'),('132','QUIET-ERRORS-132-SOURCE-MANIFEST.json')]:
 p=Path('C:/timerApp/releases/0.99.'+version+'-local/Warzone-2100-Android-0.99.'+version+'-Complete-Source.zip')
 with zipfile.ZipFile(p) as z:names.update(json.loads(z.read(marker)))
notes='''# Warzone 2100 Android 0.99.132

Small signed installer: **287.38 MB** (287,383,959 bytes). First launch downloads approximately **665 MiB** of verified game data, with pause/resume support. Existing cached data is reused. The separate Google Play AAB includes all game data through install-time Play Asset Delivery and does not use the startup downloader.

Changes since 0.99.130:

- Simple structure outlines and plain queue numbers replace the detailed build previews. Unchanged build snapshots avoid redundant redraws.
- Build catalogue separators and forced scroll snapping are removed; shared row sizing and updates are simplified.
- Technical error messages, including launch failures, are hidden while diagnostic logging remains. This changes presentation and does not repair underlying map/launch failures.
- The normal Heavy Gunner cyborg uses its correct unit image; production and Super Cyborg recipes are unchanged.

The existing multiplayer Wi-Fi/mobile-data fixes and signing identities are retained. No new gameplay or emulator tests were run, as requested; runtime performance and behavior of these changes remain unverified. The user authorized publication of the delivered APK. Previous releases remain available.

APK SHA-256: `314eec6c83caaa4a3c288a5456ad0f37b9ca867ca17743bf29c649046127d405`

[Complete matching source](https://sourceforge.net/projects/warzone2100-andriod/files/0.99.132/Warzone-2100-Android-0.99.132-Complete-Source.zip/download). Checksums and build/publication details accompany this release. The Google Play AAB is supplied separately for manual upload; it has not been submitted to Play Console.
'''
(Q/'README.md').write_text(notes);(R/'docs/releases/0.99.132.md').write_text(notes)
readme=git('show',parent+':README.md').decode();lines=readme.splitlines(keepends=True)
section='''
## Release 0.99.132

The small direct APK is 287.38 MB with verified, resumable startup game data. Google Play retains the full install-time asset pack. This update simplifies structure build previews and catalogue rows, makes technical diagnostics log-only (including launch failures), and corrects the normal Heavy Gunner artwork. Underlying map/launch failures are not repaired by hiding messages. No new gameplay/emulator tests were run, at the user's request.

See [release notes](docs/releases/0.99.132.md), [build preview changes](README-SIMPLE-BUILD-PREVIEW-0.99.131.md) and [diagnostic/artwork changes](README-QUIET-ERRORS-0.99.132.md).

'''
position=next((i+1 for i,s in enumerate(lines) if s.startswith('# ')),0);lines.insert(position,section);(R/'README.md').write_text(''.join(lines))
names.update(['README.md','docs/releases/0.99.132.md','work/publication-132/build132.py','work/publication-132/play-BUILD.json','work/publication-132/commit132.py','work/errors-art-132/SOURCE.json','docs/releases/0.99.130-published.md'])
for n in names:
 p=R/n
 if p.stat().st_size<5_000_000:
  assert not re.search(rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9_]{25,}|\bgithub_pat_[A-Za-z0-9_]{35,}',p.read_bytes()),n
index=Path(git('rev-parse','--git-path','index').decode().strip());index=index if index.is_absolute() else R/index
before=hashlib.sha256(index.read_bytes()).hexdigest();env=os.environ.copy();env['GIT_INDEX_FILE']=str(Q/('source-'+uuid.uuid4().hex+'.index'))
git('read-tree',parent,env=env)
git('add','-f','--pathspec-from-file=-','--pathspec-file-nul',input=b'\0'.join(n.encode() for n in sorted(names) if n!='AGENTS.md')+b'\0',env=env)
remote=git('show',parent+':AGENTS.md').decode();local=(R/'AGENTS.md').read_text();split=lambda s:re.split(r'(?m)(?=^#{1,2} )',s)
titles={s.splitlines()[0] for s in split(remote) if s.strip()};memory=''.join(s for s in split(local) if s.strip() and s.splitlines()[0] not in titles)+remote
blob=git('hash-object','-w','--stdin',input=memory.encode()).decode().strip();git('update-index','--cacheinfo','100644',blob,'AGENTS.md',env=env)
tree=git('write-tree',env=env).decode().strip();commit=git('commit-tree',tree,'-p',parent,input=b'Release 0.99.132: simplify build previews and quiet technical diagnostics\n\nInclude 0.99.131 preview/catalogue improvements, correct normal Heavy Gunner artwork, and preserve engine code/networking with log-only error presentation. Package small direct installer and full Play asset-delivery AAB. No new gameplay tests requested.\n').decode().strip()
branch='refs/heads/codex/release-0.99.132';git('update-ref',branch,commit,'0'*40);git('push','--atomic','origin',commit+':refs/heads/main',branch+':'+branch)
remoteSHA=git('ls-remote','origin','refs/heads/main').decode().split()[0];assert remoteSHA==commit
for n in names:
 if n!='AGENTS.md':assert git('rev-parse',commit+':'+n).decode().strip()==git('hash-object',str(R/n)).decode().strip(),n
assert hashlib.sha256(index.read_bytes()).hexdigest()==before
record={'sourcePublished':True,'commit':commit,'parent':parent,'remoteMainVerified':remoteSHA,'sourcePaths':len(names),'allSelectedSourceBlobsMatch':True,'originalIndexUnchanged':True,'testsRun':False}
(Q/'github-source-verified.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
