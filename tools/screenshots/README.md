# UI Screenshot Automation (Playwright)

The SalesCommand UI is a React SPA, so the most reliable way to capture screenshots of every feature is a headless browser.

This folder contains a simple **Playwright** script that:
1. opens the login page
2. logs in with a test user
3. visits key routes
4. writes screenshots to `tools/screenshots/output/`

## Prerequisites

- Node.js 18+ (recommended)

## Install

From this folder:

```bash
npm init -y
npm i -D playwright
npx playwright install chromium
```

## Run

```bash
BASE_URL="https://ai-sales-platform-4.preview.emergentagent.com" \
EMAIL="superadmin@salescommand.com" \
PASSWORD="demo123" \
node take_screenshots.mjs
```

Screenshots will be saved into `output/`.

## Customize

- Edit the `ROUTES` array in `take_screenshots.mjs` to add/remove pages.
- If some routes require admin access, make sure the login user has that role.
