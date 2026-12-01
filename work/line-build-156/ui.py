import qa,time,re,json,xml.etree.ElementTree as ET

def nodes():
    end=time.monotonic()+20
    while time.monotonic()<end:
        result=qa.adb('shell','uiautomator','dump','/sdcard/settings156-ui.xml')
        if b'dumped' in result:
            return list(ET.fromstring(qa.adb('shell','cat','/sdcard/settings156-ui.xml')).iter('node'))
    raise RuntimeError('Native accessibility root unavailable; no stale tree used')
def find(label=None,kind=None):
    rows=nodes()
    values=[n for n in rows if (label is None or label in [n.get('text'),n.get('content-desc')]) and (kind is None or n.get('class','').endswith(kind))]
    if not values:raise RuntimeError('Missing native control '+str((label,kind)))
    return values[-1]
def bounds(node):return list(map(int,re.findall(r'\d+',node.get('bounds'))))
def tap(label):
    n=find(label);l,t,r,b=bounds(n);qa.h['tap']((l+r)/2,(t+b)/2)
def slider(level,rect=None):
    l,t,r,b=rect if rect is not None else bounds(find(kind='SeekBar'));density=float(qa.adb('shell','wm','density').decode().split()[-1])/160
    qa.h['tap'](l+24*density+(r-l-48*density)*(level-1)/9,t+(b-t)*.76)
    actual=find(kind='SeekBar').get('content-desc');assert actual=='Menu item size, '+str(level)+' / 10',actual
    return {'level':level,'description':actual,'bounds':[l,t,r,b]}
def state():
    return [{'text':n.get('text'),'description':n.get('content-desc'),'class':n.get('class'),'checked':n.get('checked'),'bounds':bounds(n)}for n in nodes()if n.get('text')or n.get('content-desc')]
def wait_state(predicate,seconds=25):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        value=state()
        if predicate(value):return value
    raise RuntimeError('Native screen did not become ready')
def screen(name):qa.Q.joinpath(name+'.png').write_bytes(qa.adb('exec-out','screencap','-p'))
def open_settings():
    import routes
    routes.home();routes.tap('Settings');find('Close settings')

if __name__=='__main__':
    import sys
    if sys.argv[1]=='state':print(json.dumps(state()))
    elif sys.argv[1]=='level':print(json.dumps(slider(int(sys.argv[2]))))
    elif sys.argv[1]=='tap':tap(sys.argv[2])
    elif sys.argv[1]=='open':open_settings()
    elif sys.argv[1]=='screen':screen(sys.argv[2])
