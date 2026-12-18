const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({deviceScaleFactor: 2, viewport:{width:1100,height:600}});
for (const n of ['table1_conditions','table2_rule_classes']) { await p.goto('file:///tmp/claude-0/s/385586120379/scratchpad/'+n+'.html');
 await (await p.$('#c')).screenshot({path:'/home/claude/busywork/figures/'+n+'.png'}); } await b.close(); })();
