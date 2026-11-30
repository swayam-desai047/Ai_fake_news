// Renders docs/final_report/code/*.html (written by gen_code.py) to code/*.png (needs frontend/node_modules).
const path = require('path');
const fs = require('fs');
const { chromium } = require(require.resolve('playwright', { paths: [path.join(__dirname, '../../frontend'), __dirname] }));
(async () => {
  const dir = path.join(__dirname, 'code');
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 600 }, deviceScaleFactor: 2.5 });
  for (const f of fs.readdirSync(dir).filter(n => n.endsWith('.html'))) {
    await page.goto('file://' + path.join(dir, f));
    await page.locator('.panel').screenshot({ path: path.join(dir, f.replace('.html', '.png')) });
  }
  await browser.close();
  console.log('rendered code');
})();
