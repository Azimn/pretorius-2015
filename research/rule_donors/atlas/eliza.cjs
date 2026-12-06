const fs = require('node:fs');
global.window = {};
require(process.argv[2]);
(async () => {
  for (const [visit, turns] of Object.entries(JSON.parse(fs.readFileSync(process.argv[3])))) {
    const bot = window.ElizaHay.make();
    for (const input of turns) {
      const r = await bot.trace(input);
      console.log(JSON.stringify({visit,input,reply:r.output,steps:r.steps.map(s=>s.kind)}));
    }
  }
})().catch(e => { console.error(e); process.exitCode=1; });
