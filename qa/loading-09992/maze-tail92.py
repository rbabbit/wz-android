import check92 as q,time
q.ui.wait('Start escort',45);q.shot('maze-live');q.ui.tap('Back');q.ui.wait('Return to Maze Escort',12);q.shot('maze-return');q.ui.tap('Cancel');q.ui.wait('Start escort',12);q.ui.tap('Build');q.shot('maze-cancel-input');q.ui.tap('Back');q.ui.wait('Return to Maze Escort',12);q.ui.tap('Return');q.ui.wait('THE RECOVERED KEY',25);q.shot('maze-returned')
