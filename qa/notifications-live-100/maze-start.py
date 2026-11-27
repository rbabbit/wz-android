import sys
sys.path.insert(0,'qa/notifications-live-100');import check100 as q,fastqa as f
q.ui.wait('Home, Warzone');q.ui.tap('Maze Escort');q.ui.tap('CONTINUE');f.wait("!!document.querySelector('#escort-briefing[open]')",70);f.tap('#escort-briefing button');f.wait("document.getElementById('warzone-game-frame').contentWindow.QuickTowers.report().snapshot?.phase==='escort-ready'",15);f.tap('#world-header .siege-launch');f.wait("document.getElementById('warzone-game-frame').contentWindow.QuickTowers.report().snapshot?.phase==='escort-moving'",15)
q.shot('01-real-maze-moving');print('Real convoy started',flush=True)
