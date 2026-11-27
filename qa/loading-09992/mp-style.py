from pathlib import Path
p=Path('app/src/main/assets/multiplayer/index.html');s=p.read_text();s=s.replace('<span class="loading-spinner" aria-hidden="true"></span>','<span class="loading-spinner" aria-hidden="true"></span>');p.write_text(s)
p=Path('app/src/main/assets/multiplayer/multiplayer.css');s=p.read_text();s+='''
/* Approved war-table loading artwork only. Live room/HUD and return transition stay monochrome. */
#loading-cover{background:#272719 url('/warzone/ui/wt-loading-092.png') center/contain no-repeat;overflow:hidden}
#loading-cover>div{position:relative;box-sizing:border-box;width:min(100vw,222.3543vh);height:min(100vh,44.9733vw);max-width:none;padding:0}
#loading-cover h2{position:absolute;left:14%;top:77.3%;width:72%;height:3.5%;margin:0;font-family:Oswald,sans-serif;font-size:clamp(12px,2.0vh,20px);line-height:1.1;color:#eee2bf;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#loading-cover #loading-detail{position:absolute;left:14%;top:81%;width:72%;height:3.5%;min-height:0;margin:0;font-size:clamp(10px,1.6vh,15px);line-height:1.1;color:#eee2bf;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#loading-cover .loading-spinner{position:absolute;box-sizing:border-box;left:15.7%;top:86.1%;width:68.45%;height:2.4%;border:0;border-radius:2px;overflow:hidden;animation:none;background:transparent}
#loading-cover .loading-spinner:after{content:"";display:block;width:30%;height:100%;background:#eb860f;animation:wt-loading-travel 1.6s ease-in-out infinite alternate}
#loading-cover #cancel-join{position:absolute;right:2%;top:2%;margin:0;min-height:40px;min-width:88px;background:#161810;color:#eee2bf;border:1px solid #aaa080}
@keyframes wt-loading-travel{from{transform:translateX(0)}to{transform:translateX(230%)}}
@media(prefers-reduced-motion:reduce){#loading-cover .loading-spinner:after{animation:none}}
''';p.write_text(s)
