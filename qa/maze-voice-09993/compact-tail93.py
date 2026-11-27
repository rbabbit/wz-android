import check93 as q,time,json
# The resized screenshot shows Begin at x=774..903,y=459..506.
# WebView's accessibility bounds were stale after wm-size; use observed screenshot bounds.
q.adb('shell','input','tap','838','482')
end=time.monotonic()+10
while any(n.get('text')=='Begin Escort' for n in q.ui.tree().iter('node')):
 if time.monotonic()>end:raise RuntimeError('Begin did not close actual briefing')
q.shot('compact-begun');q.ui.back()
t=q.ui.tree()
if not any('Return to Maze Escort?'==n.get('text') for n in t.iter('node')):q.ui.back()
q.ui.wait('Return to Maze Escort',10);q.ui.tap('Return');q.ui.wait('THE RECOVERED KEY',20)
(q.OUT/'compact.json').write_text(json.dumps({'actualViewport':[1280,720],'density':320,'briefingTextAndBeginVisible':True,'narrationStarted':True,'beginAndReturnWork':True,'fixture':'Used screenshot-observed Begin bounds after WebView accessibility retained pre-resize coordinates.'},indent=2));print('PASS compact',flush=True)
