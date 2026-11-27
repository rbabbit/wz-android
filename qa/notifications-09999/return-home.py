import check99 as q,cwqa as c,fastqa as f
c.tap('Menu');f.wait("!document.getElementById('cw-menu').hidden");c.tap('Return to main menu');q.ui.tap('Return');q.ui.wait('Search maps');q.ui.tap('Back to previous page');q.ui.tap('Back to previous page');q.ui.wait('Home, Warzone');print('Returned through existing controls',flush=True)
