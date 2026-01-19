import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { chromium } from 'playwright';

const BASE_URL = process.env.BASE_URL || 'http://localhost:3000';
const EMAIL = process.env.EMAIL || '';
const PASSWORD = process.env.PASSWORD || '';

const OUT_DIR = path.resolve(process.cwd(), 'output');
if (!fs.existsSync(OUT_DIR)) fs.mkdirSync(OUT_DIR, { recursive: true });

// Route list mapped to v3.2 React Router configuration (see frontend/src/App.js)
const ROUTES = [
  { name: 'dashboard', path: '/dashboard' },
  { name: 'opportunities', path: '/opportunities' },
  { name: 'accounts', path: '/accounts' },
  { name: 'invoices', path: '/invoices' },
  { name: 'activity', path: '/activity' },
  { name: 'goals', path: '/goals' },
  { name: 'teams', path: '/teams' },
  { name: 'portfolios', path: '/portfolios' },
  { name: 'initiatives', path: '/initiatives' },
  { name: 'admin_integrations_tab', path: '/admin?tab=integrations' },
  { name: 'field_mapping', path: '/field-mapping' },
  { name: 'data_lake', path: '/data-lake' },
  { name: 'my_outlook', path: '/my-outlook' },
  { name: 'profile', path: '/profile' },
  { name: 'target_progress', path: '/target-progress' },
  { name: 'kpis', path: '/kpis' },
];

async function main() {
  if (!EMAIL || !PASSWORD) {
    console.error('Missing EMAIL or PASSWORD env vars');
    process.exit(1);
  }

  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await context.newPage();

  // 1) Login
  await page.goto(`${BASE_URL}/login`, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('[data-testid="login-email-input"]');
  await page.fill('[data-testid="login-email-input"]', EMAIL);
  await page.fill('[data-testid="login-password-input"]', PASSWORD);
  await page.click('[data-testid="login-submit-btn"]');

  // Wait for dashboard navigation
  await page.waitForURL('**/dashboard', { timeout: 60_000 });
  await page.waitForTimeout(2000);
  await page.screenshot({ path: path.join(OUT_DIR, 'login_success_dashboard.png'), fullPage: true });

  // 2) Visit each route and capture
  for (const r of ROUTES) {
    const url = `${BASE_URL}${r.path}`;
    console.log(`Capturing: ${r.name} -> ${url}`);

    await page.goto(url, { waitUntil: 'domcontentloaded' });

    // Give charts/grids a moment to render
    await page.waitForTimeout(2500);

    await page.screenshot({
      path: path.join(OUT_DIR, `${r.name}.png`),
      fullPage: true,
    });
  }

  await browser.close();
  console.log(`Done. Screenshots in: ${OUT_DIR}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
