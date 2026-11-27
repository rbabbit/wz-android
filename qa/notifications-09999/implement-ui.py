from pathlib import Path
r=Path('.');p=r/'app/src/main/java/com/rbabbit/blocknight/warzone/MainActivity.java';s=p.read_text();old='+ "if(window.WarzoneNotices)m.preRun.push(window.WarzoneNotices.prepare);return m;};})()"';new='''+ "m.preRun.push(x=>{x.FS.mkdirTree('/tmp');x.FS.writeFile('/tmp/warzone-notification-theme-v99','1');});"
            + "if(window.WarzoneNotices)m.preRun.push(window.WarzoneNotices.prepare);"
            + "for(const d of [document,window.parent?.WarzoneHost?window.parent.document:null].filter(Boolean)){"
            + "if(!d.querySelector('link[data-battle-notifications]')){const l=d.createElement('link');l.rel='stylesheet';"
            + "l.href='/warzone/ui/battle-notifications.css';l.dataset.battleNotifications='true';d.head.appendChild(l);}}"
            + "return m;};})()"''';assert s.count(old)==1;s=s.replace(old,new)
s=s.replace('if (isDuelBattle() || root == null) {\n      Toast.makeText(this, message, longer ?', 'if (root == null) {\n      Toast.makeText(this, message, longer ?')
s=s.replace('background.setCornerRadius(dp(6));\n    notice.setBackground(background);','background.setCornerRadius(dp(6));\n    background.setStroke(dp(1), InGameTheme.SECONDARY);\n    notice.setBackground(background);')
s=s.replace('params.topMargin = dp(64);','params.topMargin = dp(isQuickTowersBattle() || isMazeEscortBattle() ? 105 : 64);')
s=s.replace('loading.setTextColor(isDuelBattle() ? 0xFFFF8B7B : InGameTheme.TEXT);','loading.setTextColor(InGameTheme.TEXT);');p.write_text(s)
p=r/'app/src/main/assets/warzone-towers-notices.js';s=p.read_text().replace("    module.FS.writeFile('/tmp/warzone-mobile-unit-loss', '1');", "    module.FS.writeFile('/tmp/warzone-mobile-unit-loss', '1');\n    module.FS.writeFile('/tmp/warzone-notification-theme-v99', '1');")
anchor='  const multiplayer = window.__warzoneMultiplayerMode === true;';s=s.replace(anchor,"""  for (const target of new Set([doc,document])) {
    if (!target.querySelector('link[data-battle-notifications]')) {
      const link=target.createElement('link');link.rel='stylesheet';link.href='/warzone/ui/battle-notifications.css';
      link.dataset.battleNotifications='true';target.head.appendChild(link);
    }
  }
"""+anchor);p.write_text(s)
p=r/'app/build.gradle.kts';p.write_text(p.read_text().replace('95_000_198','95_000_199').replace('0.99.98','0.99.99'))
