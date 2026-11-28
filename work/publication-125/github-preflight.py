from pathlib import Path
import importlib.util,json
r=Path.cwd();spec=importlib.util.spec_from_file_location('upload',r/'archive/v0.95-test/release-tools/publish-release.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g);g.CREDENTIAL_CWD=r
repo=g.api('GET',g.REPO);record={'fullName':repo['full_name'],'visibility':repo['visibility'],'defaultBranch':repo['default_branch'],'push':repo['permissions']['push']};(r/'work/publication-125/github-repo.json').write_text(json.dumps(record,indent=2));print(json.dumps(record))
