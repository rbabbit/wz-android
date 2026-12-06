"""Owner-only loopback proof. Public-shaped GETs read the isolated VPS QA DB."""
from pathlib import Path
from http.server import ThreadingHTTPServer
import importlib.util,json
from urllib.request import urlopen
from urllib.error import HTTPError,URLError

SITE=Path('C:/timerApp/sites/wz2100-redesign-20261205/compact-production')
spec=importlib.util.spec_from_file_location('compact_production_review',SITE/'serve.py')
hub=importlib.util.module_from_spec(spec);spec.loader.exec_module(hub)

def private_proxy(path,query):
    if path not in hub.PUBLIC_APIS:return 404,{'error':'Unlisted local proof route'}
    try:
        with urlopen('http://127.0.0.1:8982'+path+('?' + query if query else ''),timeout=5) as response:
            return response.status,json.load(response)
    except HTTPError as error:return error.code,{'error':'Private proof data unavailable'}
    except (URLError,ValueError):return 503,{'error':'Owner SSH tunnel unavailable'}

hub.public_proxy=private_proxy
if __name__=='__main__':
    with ThreadingHTTPServer(('127.0.0.1',8981),hub.Handler) as server:
        server.public=(SITE/'candidate/public').resolve()
        print('Private205 VPS proof: http://127.0.0.1:8981/',flush=True)
        server.serve_forever()
