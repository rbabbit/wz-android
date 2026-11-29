from pathlib import Path
import importlib.util,json
s=importlib.util.spec_from_file_location('v',Path('work/publication-128/publish-vps.py'));v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
code=r'''
from pathlib import Path
import hashlib,json,shutil
canonical=Path('/srv/wz2100/public/downloads/warzone/warzone2100-andriod.apk')
assert canonical.stat().st_size==1020061276 and hashlib.file_digest(canonical.open('rb'),'sha256').hexdigest()=='eb1d0a512b9cefb3ee28f8da743d2c18833604f190f2ddb5bef510c87591e437'
partial=Path('/root/warzone-update-backups/20261129T120110Z-ac632c46-0.99.128-before-0.99.130/warzone2100-andriod.apk')
assert partial.resolve()==partial and partial.stat().st_size==895156224 and not (partial.parent/'deployment.json').exists()
partial.unlink()
print(json.dumps({'removedOnlyThisAttemptsIncompleteCopy':True,'oldCanonicalHashVerified':True,'freeBytes':shutil.disk_usage(canonical.parent).free}))
'''
print(json.dumps(v.remote(code,{})))
