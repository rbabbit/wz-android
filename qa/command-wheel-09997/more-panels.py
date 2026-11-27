import check97 as q,json
q.ui.tap('Design');q.ui.wait('UNIT DESIGNER');q.shot('designer-1');q.ui.tap('Blueprints');q.ui.wait('BLUEPRINTS');q.shot('blueprints-1');q.ui.tap('Close MANUFACTURING');q.ui.tap('Menu');q.ui.wait('Orders');q.shot('menu-1');q.ui.tap('Orders');q.ui.wait('ORDERS');q.shot('orders-1');print(q.ui.labels()[-15:])
