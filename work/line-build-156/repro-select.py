import qa,json
qa.tap('#wt-sidebar-catalogue [data-build=PillBox5]',True)
qa.wait('__warzoneCommands.report().placement==="PillBox5"')
s=qa.evaluate('__warzoneCommands.report()');(qa.Q/'baseline-selected.json').write_text(json.dumps(s,indent=2))
pts=qa.evaluate('(()=>{const t=WarzoneTerrain,v=t.view(),r=parent.document.querySelector("#wt-build-sidebar").getBoundingClientRect(),a=[];for(let y=17;y<29;y++)for(let x=16;x<34;x++){const z=t.heightAt(x*128+64,y*128+64),p=z===null?null:t.project(x*128+64,y*128+64,z);if(p&&p.x>r.right+20&&p.x<v.width-180&&p.y>100&&p.y<v.height-60)a.push({x,y,p});}return a})()')
(qa.Q/'baseline-projected.json').write_text(json.dumps(pts,indent=2));print(json.dumps(pts)[:4000]);qa.capture('baseline-selected')
