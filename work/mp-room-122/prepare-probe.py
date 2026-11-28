from pathlib import Path
import shutil
R=Path.cwd();Q=R/'work/mp-room-122/probe';Q.mkdir(exist_ok=True);(Q/'src').mkdir(exist_ok=True)
old=R/'work/rewards-feedback-119/probe'
for name in ['build-probe.py','AndroidManifest.xml']:shutil.copy2(old/name,Q/name)
s=(old/'src/WheelProbe.java').read_text();anchor='    if(action.startsWith("feedback"))'
assert anchor in s
s=s.replace(anchor,'''    if(action.equals("mp-state")){
     WebView web=(WebView)fieldValue(a,"webView");int[] origin=new int[2];web.getLocationOnScreen(origin);
     JSONObject data=new JSONObject().put("landingGeneration",fieldValue(a,"landingGeneration")).put("sessionActive",fieldValue(a,"sessionActive"))
       .put("x",origin[0]).put("y",origin[1]).put("width",web.getWidth()).put("height",web.getHeight()).put("scale",web.getScaleX());
     write(id,data.toString());return;
    }
'''+anchor)
(Q/'src/WheelProbe.java').write_text(s)
