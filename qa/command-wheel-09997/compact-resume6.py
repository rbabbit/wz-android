import check97 as q,cwqa as c
c.tap('Open command wheel');c.tap('Units');c.layout('compact-standard-units6');q.ui.back();c.tap('Open command wheel');c.tap('Research');q.shot('compact-research6');q.ui.back();print(q.evaluate('JSON.stringify(window.WarzoneCommandWheel.report())'))
