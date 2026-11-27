import check95 as q,json,re,sys
name=sys.argv[1];w,h,d=(1280,720,320) if name=='compact' else (2048,1536,240)
q.adb('shell','wm','size',f'{w}x{h}');q.adb('shell','wm','density',str(d));q.home();q.ui.tap('FFA');q.ui.wait('START FFA');q.ui.tap('MAPS');q.ui.wait('Search maps');q.shot(name+'-maps')
t=q.ui.tree();required=['Search maps by name or author','Filter maps by player count or downloaded maps','Game type: free for all or teams','Difficulty Easy','Difficulty Medium','Difficulty Hard','Back to previous page']
for label in required:
 n=next(n for n in t.iter('node') if n.get('content-desc')==label);x1,y1,x2,y2=map(int,re.findall(r'\d+',n.get('bounds')));assert 0<=x1<x2<=w and 0<=y1<y2<=h,(label,n.attrib)
preview=next(n for n in t.iter('node') if ' oil wells' in n.get('content-desc',''));x1,y1,x2,y2=map(int,re.findall(r'\d+',preview.get('bounds')));assert x2>x1 and y2-y1>35
q.ui.tap('Difficulty Medium');q.ui.tap('Difficulty Easy');q.ui.tap('Back to previous page');q.ui.wait('START FFA')
(q.OUT/(name+'.json')).write_text(json.dumps({'passed':True,'viewport':[w,h],'density':d,'allHeaderAndFooterControlsInsideViewport':True,'previewHasPositiveSpace':True,'difficultyAndBackWork':True},indent=2));print('PASS '+name,flush=True)
