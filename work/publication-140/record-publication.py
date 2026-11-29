from pathlib import Path
import datetime, hashlib, json, shutil, subprocess

R = Path('C:/timerApp/fresh-github-0994-20261119')
W = Path('C:/timerApp/languages-release-140')
Q = R / 'work/publication-140'

def read(name):
    return json.loads((Q / name).read_text(encoding='utf-8'))

def git(root, *args):
    p = subprocess.run(['git', '-C', str(root), *args], capture_output=True)
    if p.returncode:
        raise RuntimeError(p.stderr.decode(errors='replace')[-1800:])
    return p.stdout.decode().strip()

D = read('DELIVERY.json')
G = read('github-source-verified.json')
GH = read('github-release-published.json')
S = read('sourceforge-source-uploaded.json')
F = read('sourceforge-default-verified.json')
V = read('public-verified.json')
assert GH['latest'] and GH['allAssetSizesAndSHA256Verified']
assert S['sourceUploaded'] and S['streamSHA256Verified']
assert F['defaultFlagsSavedFor140'] and F['APKPublicSHA256Matches'] and F['publicDefault140Verified']
assert V['publicWebsiteNewSourceForgeLinkHashSizeVerified'] and V['publicVPSFeedVerified']
assert S['sha256'] == D['completeSourceSHA256']
record = {
    'version': '0.99.140', 'versionCode': 95000240,
    'sourceCommit': G['commit'], 'languageBaseline': '0.99.133-r6',
    'VanillaExcluded': True, 'nativeRebuilt': False,
    'APK': {**D['smallAPK'], 'published': True},
    'GitHubRelease': GH['release'], 'GitHubLatestVerified': True,
    'VPS': read('vps-deployment.json'),
    'SourceForgeAPK': read('sourceforge-files-uploaded.json'),
    'SourceForgeDefault': F, 'SourceForgeCompleteSource': S,
    'publicVerification': V, 'website': read('website-published.json'),
    'PlayAAB': D['playAAB'], 'PlayConsoleSubmitted': False,
    'newGameplayTestsRun': False, 'newEmulatorWork': False,
    'translationLimits': '41 upstream catalogs retained; unavailable custom translations fall back to English. Earlier bounded French/German menu checks only; no exhaustive language/gameplay claim.',
    'previousReleasesAndSavesPreserved': True,
    'recordedUTC': datetime.datetime.now(datetime.timezone.utc).isoformat(),
}
(Q / 'PUBLICATION.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
notes = (Q / 'README.md').read_text(encoding='utf-8')
notes += '\nPublication receipts: GitHub Latest, VPS APK/feed/hash, website exact SourceForge140 link and SourceForge saved default flags verified. Complete matching source transferred with SHA-256 stream verification and server acknowledgements. Previous releases retained. No new gameplay/emulator checks or Play Console submission.\n'
(W / 'docs/releases/0.99.140-published.md').write_text(notes, encoding='utf-8')
agents = W / 'AGENTS.md'
memory = '\n\n## Published language-only release 0.99.140\n\n2026-11-29: User explicitly authorized GitHub, VPS/hash, SourceForge/notes and delivery of a signed Google Play AAB for retained language support. Release140/code95000240 restores language-only133r6, excluding the abandoned Vanilla UI project. All41 upstream catalogs are retained with English fallback for unavailable translations; Original UI and Command Wheel remain. Native engines were not rebuilt. Publication/build/hash checks only; no new gameplay/emulator tests or exhaustive translation claim. AAB delivered for manual upload, not submitted to Play Console. Preserve previous APKs/source/saves and the dirty original checkout. See docs/releases/0.99.140-published.md and work/publication-140/PUBLICATION.json.\n'
assert '## Published language-only release 0.99.140' not in agents.read_text(encoding='utf-8')
agents.write_text(agents.read_text(encoding='utf-8') + memory, encoding='utf-8')
names = ['AUTHORIZATION.json', 'DELIVERY.json', 'SOURCE.json', 'VERIFICATION.json',
         'asset-parity.json', 'github-source-verified.json', 'github-release-published.json',
         'public-verified.json', 'sourceforge-files-uploaded.json',
         'sourceforge-source-uploaded.json', 'sourceforge-default-verified.json',
         'vps-deployment.json', 'website-published.json', 'PUBLICATION.json',
         'README.md', 'SHA256SUMS.txt', 'record-publication.py']
dest = W / 'work/publication-140'
dest.mkdir(parents=True, exist_ok=True)
for name in names:
    shutil.copy2(Q / name, dest / name)
parent = git(W, 'ls-remote', 'origin', 'refs/heads/main').split()[0]
assert parent == G['commit'] and git(W, 'rev-parse', 'HEAD') == parent
index = Path(git(R, 'rev-parse', '--git-path', 'index'))
if not index.is_absolute():
    index = R / index
before = hashlib.sha256(index.read_bytes()).hexdigest()
paths = ['AGENTS.md', 'docs/releases/0.99.140-published.md'] + ['work/publication-140/' + n for n in names]
git(W, 'add', '-f', '--', *paths)
staged = set(git(W, 'diff', '--cached', '--name-only').splitlines())
assert staged <= set(paths) and {'AGENTS.md', 'docs/releases/0.99.140-published.md', 'work/publication-140/PUBLICATION.json'} <= staged
git(W, 'commit', '-m', 'Record language-only 0.99.140 publication and signed Play bundle')
commit = git(W, 'rev-parse', 'HEAD')
for rel in paths:
    assert git(W, 'rev-parse', commit + ':' + rel) == git(W, 'hash-object', '--path=' + rel, rel), rel
git(W, 'push', '--atomic', 'origin', commit + ':refs/heads/main', commit + ':refs/heads/codex/release-0.99.140')
remote = git(W, 'ls-remote', 'origin', 'refs/heads/main').split()[0]
assert remote == commit and hashlib.sha256(index.read_bytes()).hexdigest() == before
receipt = {'commit': commit, 'remoteMainVerified': remote, 'sourceCommit': parent,
           'originalIndexUnchanged': True, 'allPublishedReceiptBlobsMatch': True,
           'publishedPaths': len(staged), 'privateBuildHelperExcluded': True}
(Q / 'github-publication-verified.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt), flush=True)
