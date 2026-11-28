"""Stream the hash-bound source via VPS without storing credentials or 4GB there."""
from pathlib import Path
import base64, importlib.util, json, shlex, subprocess, sys, urllib.request, urllib.error
from urllib.parse import urlsplit

ROOT=Path.cwd(); Q=ROOT/'work/publication-125'
def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
g=module('github',ROOT/'archive/v0.95-test/release-tools/publish-release.py');g.CREDENTIAL_CWD=ROOT
v=module('vps',Q/'publish-vps.py')

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def signed_url(asset_id):
    req=urllib.request.Request('https://api.github.com'+g.REPO+'/releases/assets/'+str(asset_id),headers={'Authorization':'Bearer '+g.token(),'Accept':'application/octet-stream','X-GitHub-Api-Version':'2022-11-28','User-Agent':'Warzone125-Release'})
    try:
        urllib.request.build_opener(NoRedirect).open(req,timeout=60)
    except urllib.error.HTTPError as e:
        if e.code!=302:raise RuntimeError('Asset download did not return an authorized redirect') from None
        url=e.headers.get('Location','')
        parsed=urlsplit(url)
        if parsed.scheme!='https' or parsed.hostname!='release-assets.githubusercontent.com':raise RuntimeError('Unexpected asset storage host')
        return url
    raise RuntimeError('Missing asset storage redirect')

REMOTE=r'''
from pathlib import Path
from hashlib import sha256
import importlib.util,json,subprocess,sys,urllib.request,uuid,shlex
request=json.loads(sys.stdin.readline())
spec=importlib.util.spec_from_file_location('sf','/opt/wz2100-sourceforge/wz2100_sourceforge.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
folder=m.SF_DIR+'/0.99.125'
source=request['source'];target=folder+'/'+source['name'];temp='.'+source['name']+'.upload-'+uuid.uuid4().hex
def emit(x):print(json.dumps(x),flush=True)
def ack(p):
    if p.stdout.read(1)!=b'\0':raise RuntimeError('SourceForge SCP acknowledgement failed')
def check_scp_file(row):
    p=subprocess.Popen(['ssh',*m.SSH_OPTIONS,m.SF_REMOTE,'scp -f '+shlex.quote(folder+'/'+row['name'])],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    p.stdin.write(b'\0');p.stdin.flush();header=p.stdout.readline()
    if not header.startswith(b'C'):raise RuntimeError('SourceForge SCP file header failed')
    mode,length,name=header.rstrip(b'\n').split(b' ',2)
    if int(length)!=row['bytes'] or name.decode()!=row['name']:raise RuntimeError('SourceForge stored filename/length differ')
    p.stdin.write(b'\0');p.stdin.flush();h=sha256();left=int(length)
    while left:
        data=p.stdout.read(min(4*1024*1024,left))
        if not data:raise RuntimeError('SourceForge stored file was truncated')
        h.update(data);left-=len(data)
    ack(p);p.stdin.write(b'\0');p.stdin.flush();p.stdin.close();p.stdout.close()
    if p.wait(timeout=120)!=0:raise RuntimeError('SourceForge stored-file check failed')
    if h.hexdigest()!=row['sha256']:raise RuntimeError('SourceForge stored hash differs')
    emit({'verifiedStoredFile':row['name'],'bytes':row['bytes'],'sha256':h.hexdigest()})
    return dict(name=row['name'],bytes=row['bytes'],sha256=h.hexdigest(),storedReadbackVerified=True)
probe=subprocess.run(['sftp',*m.SSH_OPTIONS,'-b','-',m.SF_REMOTE],input='ls '+target+'\n',text=True,capture_output=True)
if probe.returncode!=0:
    p=subprocess.Popen(['ssh',*m.SSH_OPTIONS,m.SF_REMOTE,'scp -t '+shlex.quote(folder)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    ack(p);p.stdin.write(('C0644 '+str(source['bytes'])+' '+temp+'\n').encode());p.stdin.flush();ack(p)
    whole=sha256();total=0;last=0
    for part in request['parts']:
        h=sha256();n=0
        with urllib.request.urlopen(part['url'],timeout=120) as response:
            if response.status!=200:raise RuntimeError('Source storage HTTP status differs')
            while True:
                data=response.read(4*1024*1024)
                if not data:break
                p.stdin.write(data);h.update(data);whole.update(data);n+=len(data);total+=len(data)
                if total-last>=128*1024*1024:
                    emit({'sourceUploadBytes':total,'total':source['bytes']});last=total
        if n!=part['bytes'] or h.hexdigest()!=part['sha256']:raise RuntimeError('Source part streamed hash/length differ')
    if total!=source['bytes'] or whole.hexdigest()!=source['sha256']:raise RuntimeError('Complete streamed source hash/length differ')
    p.stdin.write(b'\0');p.stdin.flush();ack(p);p.stdin.close();p.stdout.close()
    if p.wait(timeout=120)!=0:raise RuntimeError('SourceForge source upload failed')
    result=subprocess.run(['sftp',*m.SSH_OPTIONS,'-b','-',m.SF_REMOTE],input='rename '+folder+'/'+temp+' '+target+'\n',text=True,capture_output=True)
    if result.returncode:raise RuntimeError('SourceForge source promotion failed')
    emit({'sourceUploaded':True,'streamSHA256Verified':True})
verified=[check_scp_file(row) for row in request['files']]
emit({'final':True,'published':True,'version':'0.99.125','allStoredHashesVerified':True,'files':verified,'sourceforgeURL':'https://sourceforge.net/projects/warzone2100-andriod/files/0.99.125/','READMEVisible':True,'defaultDownload':'Warzone-2100-Android-0.99.125.apk'})
'''

def main():
    assert (Q/'github-published.json').exists()
    release=g.api('GET',g.REPO+'/releases/tags/v0.99.125');assets={a['name']:a for a in g.assets_for(release)}
    parts=json.loads((Q/'source-parts.json').read_text());files=json.loads((Q/'sf-assets.json').read_text())
    for part in parts:
        a=assets[part['name']];assert a['size']==part['bytes'] and a['digest']=='sha256:'+part['sha256'];part['url']=signed_url(a['id'])
    source=next(x for x in files if x['name'].endswith('.zip'))
    encoded=base64.b64encode(REMOTE.encode()).decode();command='python3 -c '+shlex.quote('import base64;exec(base64.b64decode('+repr(encoded)+'))')
    proc=subprocess.Popen(['ssh',*v.OPTIONS,v.HOST,command],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    proc.stdin.write(json.dumps(dict(source=source,parts=parts,files=files))+'\n');proc.stdin.flush();proc.stdin.close()
    final=None
    for line in proc.stdout:
        row=json.loads(line);print(json.dumps(row),flush=True)
        if row.get('final'):final=row
    rc=proc.wait()
    if rc or not final:raise RuntimeError('SourceForge streaming/verification did not complete; private remote diagnostics not logged')
    (Q/'sourceforge-verified.json').write_text(json.dumps(final,indent=2))
if __name__=='__main__':
    try:main()
    except Exception as exc:
        print('Stopped: '+type(exc).__name__+'; credential-bearing diagnostic details suppressed',flush=True);sys.exit(1)
