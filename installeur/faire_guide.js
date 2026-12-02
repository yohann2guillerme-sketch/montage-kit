// Fabrique le guide PDF d'installation à partir de installeur/guide-installation.html (Chromium de Playwright).
//   node installeur/faire_guide.js <sortie.pdf>
const {chromium} = require('playwright');
const path = require('path');
(async () => {
  const sortie = process.argv[2] || 'Guide-installation-Windows.pdf';
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + path.resolve(__dirname, 'guide-installation.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({path: sortie, format: 'A4', printBackground: true, preferCSSPageSize: true});
  await b.close();
  console.log('PDF :', sortie);
})();
