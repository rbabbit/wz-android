import sys,json
sys.path.insert(0,'qa/notifications-live-100');import check100 as q,fastqa as f
q.ui.tap('Load Alpha campaign, Campaign checkpoint');f.wait("document.getElementById('warzone-game-frame')?.contentWindow?.__warzoneCampaign?.report?.().nativeState?.gameTime>110000",70);q.shot('28-real-campaign-resumed');print(q.evaluate("JSON.stringify(document.getElementById('warzone-game-frame').contentWindow.__warzoneCampaign.report())").__str__()[:1800])
