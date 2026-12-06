"""Root review entry point; no deployment occurs on import.

python -B deploy.py prepare|activate|rollback --run <unique-label>
"""
import argparse
from base64 import b64encode
import json
from pathlib import Path
import runpy

HERE=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase',choices=['prepare','activate','rollback'])
    parser.add_argument('--run',required=True)
    args=parser.parse_args()
    manifest=json.loads((HERE/'manifest.json').read_text())
    payload={'phase':args.phase,'run':args.run,'manifest':manifest,
        'files':{name:b64encode((HERE/name).read_bytes()).decode() for name in manifest['files']},
        'transform':b64encode((HERE/'caddy_transform.py').read_bytes()).decode()}
    remote=runpy.run_path(str(HERE.parents[1]/'publication-128/publish-vps.py'))['remote']
    try:result=remote((HERE/'remote_deploy.py').read_text(),payload)
    except Exception as error:raise SystemExit('Remote phase failed; private transport/configuration details withheld ('+type(error).__name__+').') from None
    (HERE/(args.phase+'-'+args.run+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
