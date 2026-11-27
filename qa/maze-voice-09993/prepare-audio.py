"""Download existing synthesis results and split to small OGG assets. Never synthesizes."""
from pathlib import Path
import bisect, concurrent.futures, hashlib, json, re, subprocess, urllib.request, wave
import imageio_ffmpeg

ROOT=Path(__file__).resolve().parents[2]; Q=Path(__file__).resolve().parent
OUT=ROOT/'app/src/main/assets/warzone/maze-voice'
MASTERS=Path('C:/timerApp/releases/maze-narration-09993-masters')
FF=imageio_ffmpeg.get_ffmpeg_exe()
PLAN=json.loads((Q/'generation-plan.json').read_text())
norm=lambda s:re.sub('[^a-z0-9]','',s.lower())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def prepare(path):
    record=json.loads(path.read_text()); mission=record['mission']; result=record['result']
    words=result['original_words']; script=record['request']['text']
    assert norm(''.join(w['text'] for w in words))==norm(script),(mission,'returned word coverage')
    assert ',' not in script
    original=MASTERS/('mission-%02d.wav'%mission)
    if not original.exists():
        data=urllib.request.urlopen(result['audio_url'],timeout=45).read()
        assert data[:4]==b'RIFF' and data[8:12]==b'WAVE'
        original.write_bytes(data)
    with wave.open(str(original),'rb') as w:
        duration=w.getnframes()/w.getframerate()
        assert abs(duration-result['duration'])<.1
    cumulative=[];size=0
    for w in words:size+=len(norm(w['text']));cumulative.append(size)
    cursor=0;first=0;clips={};details=[]
    for segment in record['segments']:
        cursor+=len(norm(segment['text']));last=bisect.bisect_left(cumulative,cursor)
        assert cumulative[last]==cursor and last>=first,(mission,segment['id'])
        start=max(0,words[first]['start_time']-.10)
        if first:start=max(start,(words[first-1]['end_time']+words[first]['start_time'])/2)
        end=min(duration,words[last]['end_time']+.20)
        if last+1<len(words):end=min(end,(words[last]['end_time']+words[last+1]['start_time'])/2)
        assert start<=words[first]['start_time'] and end>=words[last]['end_time']
        relative=('common/failed.ogg' if segment['id']=='failed' else 'mission-%02d/%s.ogg'%(mission,segment['id']))
        destination=OUT/relative;destination.parent.mkdir(parents=True,exist_ok=True)
        if not destination.exists():
            length=end-start
            filters='atrim=start=%.6f:end=%.6f,asetpts=PTS-STARTPTS,afade=t=in:d=0.005,afade=t=out:st=%.6f:d=0.005'%(start,end,max(0,length-.005))
            run=subprocess.run([FF,'-v','error','-nostdin','-n','-i',str(original),'-af',filters,'-ar','22050','-ac','1','-c:a','libvorbis','-q:a','1',str(destination)],capture_output=True,check=True)
        assert destination.read_bytes()[:4]==b'OggS'
        decoded=subprocess.run([FF,'-v','error','-i',str(destination),'-ar','22050','-ac','1','-f','s16le','-'],capture_output=True,check=True).stdout
        actual=len(decoded)/2/22050
        assert abs(actual-(end-start))<.15,(relative,actual,end-start)
        entry={'file':relative,'text':segment['text'],'duration':round(actual,4),'bytes':destination.stat().st_size,'sha256':sha(destination)}
        if 'speaker' in segment:entry['speaker']=segment['speaker']
        clips[segment['id']]=entry
        details.append({'id':segment['id'],'sourceIn':start,'sourceOut':end,'sourceFirstWord':first,'sourceLastWord':last,'wordCoverageVerified':True,**entry})
        first=last+1
    assert first==len(words)
    (Q/'segments').mkdir(exist_ok=True)
    (Q/'segments'/('mission-%02d.json'%mission)).write_text(json.dumps({'mission':mission,'source':str(original),'sourceSHA256':sha(original),'duration':duration,'clips':details},indent=2))
    print('Prepared mission',mission,len(clips),'clips',flush=True)
    return {'id':mission,'title':PLAN['missions'][mission-1]['title'],'clips':clips}

if __name__=='__main__':
    paths=sorted((Q/'generation').glob('mission-*.json'));assert len(paths)==15
    OUT.mkdir(parents=True,exist_ok=True);MASTERS.mkdir(parents=True,exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:missions=list(pool.map(prepare,paths))
    missions.sort(key=lambda x:x['id']);failed=missions[0]['clips'].pop('failed')
    manifest={'version':1,'voice':'Prunella - Stately & Evocative','voiceId':PLAN['voiceId'],'locale':'en-GB','format':'Vorbis OGG','sampleRate':22050,'channels':1,'missions':missions,'failed':failed}
    assert sum(len(m['clips']) for m in missions)+1==138
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2))
    report={'generationCalls':15,'clips':138,'originalSeconds':sum(json.loads((Q/'segments'/('mission-%02d.json'%m['id'])).read_text())['duration'] for m in missions),'oggBytes':sum(p.stat().st_size for p in OUT.rglob('*.ogg')),'rawWAVBytes':sum(p.stat().st_size for p in MASTERS.glob('*.wav')),'allClipsDecoded':True,'allReturnedWordsCovered':True,'sourceMasters':str(MASTERS)}
    (Q/'audio-validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2),flush=True)
