// Print the HTML version of the manuscript to PDF with the pre-installed Chromium (Playwright).
const { chromium } = require('playwright');
(async () => {
  const [html, pdf] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + html, { waitUntil: 'load' });
  await p.pdf({ path: pdf, format: 'A4', printBackground: true, displayHeaderFooter: true,
    headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-size:9pt;width:100%;text-align:center;font-family:serif"><span class="pageNumber"></span></div>',
    margin: { top: '2.5cm', bottom: '2.5cm', left: '2.2cm', right: '2.2cm' } });
  await b.close();
})();
