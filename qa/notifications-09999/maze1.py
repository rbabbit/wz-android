import sys,json
sys.path.insert(0,'qa/notifications-09999');import check99 as q,fastqa as f
q.ui.tap('Maze Escort');q.ui.tap('CONTINUE');f.wait("!!document.querySelector('#escort-briefing[open]')",55);f.tap('#escort-briefing button');f.wait("!!document.querySelector('#escort-radio:not([hidden])')",30);q.shot('maze-radio-candidate1');print(q.evaluate("(()=>{let e=document.querySelector('#escort-radio');let h=document.querySelector('#world-header');return JSON.stringify({radio:e.getBoundingClientRect().toJSON(),header:h.getBoundingClientRect().toJSON(),text:e.innerText});})()"),flush=True)
