# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: e2e.test.js >> DSir Core Content E2E Tests >> Business Studies chapter navigation
- Location: e2e.test.js:31:3

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: locator('text=Nature and Purpose of Business')
Expected: visible
Timeout: 5000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" locator('text=Nature and Purpose of Business') with timeout 5000ms
  - waiting for locator('text=Nature and Purpose of Business')

```

```yaml
- text: Internal Server Error
```

# Test source

```ts
  1  | import { test, expect } from '@playwright/test';
  2  | 
  3  | const BASE_URL = 'http://localhost:3000';
  4  | 
  5  | // Core content pages that don't require authentication
  6  | test.describe('DSir Core Content E2E Tests', () => {
  7  |   test.beforeEach(async ({ page }) => {
  8  |     await page.goto(BASE_URL);
  9  |   });
  10 | 
  11 |   test('Home page loads', async ({ page }) => {
  12 |     await page.goto(BASE_URL);
  13 |     await expect(page.locator('text=DSir')).toBeVisible();
  14 |   });
  15 | 
  16 |   test('Learn page shows all 5 subjects', async ({ page }) => {
  17 |     await page.goto(`${BASE_URL}/learn`);
  18 |     await expect(page.locator('text=Accountancy')).toBeVisible();
  19 |     await expect(page.locator('text=Business Studies')).toBeVisible();
  20 |     await expect(page.locator('text=Economics')).toBeVisible();
  21 |     await expect(page.locator('text=English Core')).toBeVisible();
  22 |     await expect(page.locator('text=Computer Science')).toBeVisible();
  23 |   });
  24 | 
  25 |   test('Accountancy chapter navigation', async ({ page }) => {
  26 |     await page.goto(`${BASE_URL}/learn/ACCOUNTANCY`);
  27 |     await expect(page.locator('text=Introduction to Accounting')).toBeVisible();
  28 |     await expect(page.locator('text=Theory Base of Accounting')).toBeVisible();
  29 |   });
  30 | 
  31 |   test('Business Studies chapter navigation', async ({ page }) => {
  32 |     await page.goto(`${BASE_URL}/learn/BUSINESS_STUDIES`);
> 33 |     await expect(page.locator('text=Nature and Purpose of Business')).toBeVisible();
     |                                                                       ^ Error: expect(locator).toBeVisible() failed
  34 |     await expect(page.locator('text=Forms of Business Organisations')).toBeVisible();
  35 |   });
  36 | 
  37 |   test('Economics chapter navigation', async ({ page }) => {
  38 |     await page.goto(`${BASE_URL}/learn/ECONOMICS`);
  39 |     await expect(page.locator('text=Introduction to Economics')).toBeVisible();
  40 |     await expect(page.locator('text=Consumer Equilibrium and Demand')).toBeVisible();
  41 |   });
  42 | 
  43 |   test('English Core chapter navigation', async ({ page }) => {
  44 |     await page.goto(`${BASE_URL}/learn/ENGLISH_CORE`);
  45 |     await expect(page.locator('text=Reading Comprehension')).toBeVisible();
  46 |     await expect(page.locator('text=Creative Writing Skills')).toBeVisible();
  47 |   });
  48 | 
  49 |   test('Computer Science chapter navigation', async ({ page }) => {
  50 |     await page.goto(`${BASE_URL}/learn/COMPUTER_SCIENCE`);
  51 |     await expect(page.locator('text=Computer System')).toBeVisible();
  52 |     await expect(page.locator('text=Introduction to Python')).toBeVisible();
  53 |   });
  54 | 
  55 |   test('Topic page renders lesson content', async ({ page }) => {
  56 |     await page.goto(`${BASE_URL}/learn/ACCOUNTANCY/CH_1/T_1_4`);
  57 |     await expect(page.locator('text=Accounting Equation')).toBeVisible();
  58 |   });
  59 | 
  60 |   test('Mobile viewport - Learn page', async ({ page }) => {
  61 |     await page.setViewportSize({ width: 375, height: 812 });
  62 |     await page.goto(`${BASE_URL}/learn`);
  63 |     await expect(page.locator('text=Accountancy')).toBeVisible();
  64 |   });
  65 | 
  66 |   test('Desktop viewport - Learn page', async ({ page }) => {
  67 |     await page.setViewportSize({ width: 1440, height: 900 });
  68 |     await page.goto(`${BASE_URL}/learn`);
  69 |     await expect(page.locator('text=Accountancy')).toBeVisible();
  70 |   });
  71 | 
  72 |   test('Practice page loads', async ({ page }) => {
  73 |     await page.goto(`${BASE_URL}/practice`);
  74 |     await expect(page.locator('text=Practice')).toBeVisible();
  75 |   });
  76 | });
```