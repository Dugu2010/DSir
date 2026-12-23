const { chromium } = require('playwright');

const VIEWPORTS = [
  { name: 'mobile', width: 375, height: 812 },
  { name: 'tablet', width: 768, height: 1024 },
  { name: 'desktop', width: 1440, height: 900 },
];

const PAGES = [
  { path: '/', name: 'home' },
  { path: '/learn', name: 'learn-subjects' },
  { path: '/learn/ACCOUNTANCY', name: 'accountancy-chapters' },
  { path: '/learn/BUSINESS_STUDIES', name: 'business-studies-chapters' },
  { path: '/learn/ECONOMICS', name: 'economics-chapters' },
  { path: '/learn/ENGLISH_CORE', name: 'english-core-chapters' },
  { path: '/learn/COMPUTER_SCIENCE', name: 'computer-science-chapters' },
  { path: '/learn/ACCOUNTANCY/CH_1', name: 'accountancy-ch1-topics' },
  { path: '/learn/ACCOUNTANCY/CH_1/T_1_4', name: 'accountancy-topic-lesson' },
  { path: '/learn/BUSINESS_STUDIES/CH_1', name: 'business-studies-ch1-topics' },
  { path: '/learn/ECONOMICS/CH_2', name: 'economics-ch2-topics' },
  { path: '/learn/ENGLISH_CORE/CH_2', name: 'english-core-ch2-topics' },
  { path: '/learn/COMPUTER_SCIENCE/CH_4', name: 'computer-science-ch4-topics' },
  { path: '/dashboard', name: 'dashboard' },
  { path: '/practice', name: 'practice' },
  { path: '/examinations', name: 'examinations' },
  { path: '/revision', name: 'revision' },
  { path: '/planner', name: 'planner' },
  { path: '/ai-tutor', name: 'ai-tutor' },
  { path: '/mistakes', name: 'mistakes' },
  { path: '/progress', name: 'progress' },
];

(async () => {
  const browser = await chromium.launch();
  const context = await browser.newContext();

  for (const vp of VIEWPORTS) {
    await context.setViewportSize({ width: vp.width, height: vp.height });
    const page = await context.newPage();

    for (const pg of PAGES) {
      try {
        const url = `http://localhost:3000${pg.path}`;
        await page.goto(url, { waitUntil: 'networkidle', timeout: 10000 });
        await page.waitForTimeout(1000);
        await page.screenshot({
          path: `audit-artifacts/${vp.name}-${pg.name}.png`,
          fullPage: true,
        });
        console.log(`✓ ${vp.name}/${pg.name}`);
      } catch (err) {
        console.log(`✗ ${vp.name}/${pg.name}: ${err.message}`);
      }
    }
    await page.close();
  }

  await browser.close();
  console.log('\nAll screenshots captured in audit-artifacts/');
})();
