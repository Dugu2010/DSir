import { test, expect } from '@playwright/test';

const BASE_URL = 'http://localhost:3000';

// Core content pages that don't require authentication
test.describe('DSir Core Content E2E Tests', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto(BASE_URL);
  });

  test('Home page loads', async ({ page }) => {
    await page.goto(BASE_URL);
    await expect(page.locator('text=DSir')).toBeVisible();
  });

  test('Learn page shows all 5 subjects', async ({ page }) => {
    await page.goto(`${BASE_URL}/learn`);
    await expect(page.locator('text=Accountancy')).toBeVisible();
    await expect(page.locator('text=Business Studies')).toBeVisible();
    await expect(page.locator('text=Economics')).toBeVisible();
    await expect(page.locator('text=English Core')).toBeVisible();
    await expect(page.locator('text=Computer Science')).toBeVisible();
  });

  test('Accountancy chapter navigation', async ({ page }) => {
    await page.goto(`${BASE_URL}/learn/ACCOUNTANCY`);
    await expect(page.locator('text=Introduction to Accounting')).toBeVisible();
    await expect(page.locator('text=Theory Base of Accounting')).toBeVisible();
  });

  test('Business Studies chapter navigation', async ({ page }) => {
    await page.goto(`${BASE_URL}/learn/BUSINESS_STUDIES`);
    await expect(page.locator('text=Nature and Purpose of Business')).toBeVisible();
    await expect(page.locator('text=Forms of Business Organisations')).toBeVisible();
  });

  test('Economics chapter navigation', async ({ page }) => {
    await page.goto(`${BASE_URL}/learn/ECONOMICS`);
    await expect(page.locator('text=Introduction to Economics')).toBeVisible();
    await expect(page.locator('text=Consumer Equilibrium and Demand')).toBeVisible();
  });

  test('English Core chapter navigation', async ({ page }) => {
    await page.goto(`${BASE_URL}/learn/ENGLISH_CORE`);
    await expect(page.locator('text=Reading Comprehension')).toBeVisible();
    await expect(page.locator('text=Creative Writing Skills')).toBeVisible();
  });

  test('Computer Science chapter navigation', async ({ page }) => {
    await page.goto(`${BASE_URL}/learn/COMPUTER_SCIENCE`);
    await expect(page.locator('text=Computer System')).toBeVisible();
    await expect(page.locator('text=Introduction to Python')).toBeVisible();
  });

  test('Topic page renders lesson content', async ({ page }) => {
    await page.goto(`${BASE_URL}/learn/ACCOUNTANCY/CH_1/T_1_4`);
    await expect(page.locator('text=Accounting Equation')).toBeVisible();
  });

  test('Mobile viewport - Learn page', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await page.goto(`${BASE_URL}/learn`);
    await expect(page.locator('text=Accountancy')).toBeVisible();
  });

  test('Desktop viewport - Learn page', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(`${BASE_URL}/learn`);
    await expect(page.locator('text=Accountancy')).toBeVisible();
  });

  test('Practice page loads', async ({ page }) => {
    await page.goto(`${BASE_URL}/practice`);
    await expect(page.locator('text=Practice')).toBeVisible();
  });
});