import check97 as q
print(q.evaluate("(()=>{let e=document.querySelector('[data-cw=wheel]'),r=e.getBoundingClientRect();return JSON.stringify({r:r.toJSON(),hit:document.elementsFromPoint(r.x+r.width/2,r.y+r.height/2).map(e=>e.id+':'+e.tagName).slice(0,8),rootStyle:getComputedStyle(document.getElementById('cw-root')).zIndex});})()"))
