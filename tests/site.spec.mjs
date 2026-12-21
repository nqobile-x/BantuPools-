import { readdirSync } from 'node:fs';
import AxeBuilder from '@axe-core/playwright';
import { test as base, expect } from '@playwright/test';

const pages = readdirSync('.').filter((f) => f.endsWith('.html') && !f.startsWith('google'));
const servicePages = pages.filter((f) => f.endsWith('-johannesburg.html'));

// Google Fonts is stubbed so results do not depend on a third party.
const test = base.extend({
  page: async ({ page }, use) => {
    await page.route(/fonts\.googleapis\.com/, (route) => route.fulfill({ contentType: 'text/css', body: '' }));
    await use(page);
  },
});

for (const file of pages) {
  test(`${file}: loads cleanly and fits the screen`, async ({ page }) => {
    const errors = [];
    page.on('pageerror', (error) => errors.push(error.message));
    page.on('console', (message) => { if (message.type() === 'error') errors.push(message.text()); });
    page.on('response', (response) => { if (response.status() >= 400) errors.push(`${response.status()} ${response.url()}`); });

    await page.goto(`/${file}`);
    await expect(page.locator('h1')).toHaveCount(1);
    await expect(page).toHaveTitle(/Bantu Pools/);

    const broken = await page.locator('img').evaluateAll(async (images) => {
      const results = await Promise.all(images.map(async (img) => {
        img.loading = 'eager';
        try { await img.decode(); return null; } catch { return img.src; }
      }));
      return results.filter(Boolean);
    });
    expect(broken).toEqual([]);

    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    expect(overflow).toBeLessThanOrEqual(0);
    expect(errors).toEqual([]);
  });

  for (const theme of ['light', 'dark']) {
    test(`${file}: no serious accessibility problems in ${theme} mode`, async ({ page }) => {
      await page.emulateMedia({ colorScheme: theme, reducedMotion: 'reduce' });
      await page.addInitScript((value) => localStorage.setItem('theme', value), theme);
      await page.goto(`/${file}`);
      await page.locator('.reveal').evaluateAll((items) => items.forEach((item) => item.classList.add('in')));
      await page.evaluate(() => Promise.all(document.getAnimations()
        .filter((a) => a.effect?.getComputedTiming().iterations !== Infinity)
        .map((a) => a.finished.catch(() => undefined))));
      const { violations } = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21aa']).analyze();
      const serious = violations
        .filter((v) => ['serious', 'critical'].includes(v.impact))
        .map((v) => ({ rule: v.id, where: v.nodes.map((n) => `${n.target} ${n.any[0]?.message ?? ''}`) }));
      expect(serious).toEqual([]);
    });
  }
}

for (const file of servicePages) {
  test(`${file}: is linked from services and has its own canonical URL`, async ({ page }) => {
    await page.goto('/services.html');
    await page.locator(`#specialist-services a[href="${file}"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${file}$`));
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', `https://www.bantupools.co.za/${file}`);
    await expect(page.locator('.page-hero a[href^="https://wa.me/27836883238?text="]')).toBeVisible();
  });
}

test('every page has a unique title', async ({ page }) => {
  const titles = [];
  for (const file of pages) {
    await page.goto(`/${file}`, { waitUntil: 'domcontentloaded' });
    titles.push(await page.title());
  }
  expect(new Set(titles).size).toBe(pages.length);
});

test('quote form opens WhatsApp with the chosen service and area', async ({ page, context }) => {
  // Never contact WhatsApp from a test.
  await context.route(/wa\.me/, (route) => route.fulfill({ contentType: 'text/html', body: 'stub' }));
  await page.goto('/index.html');
  await page.locator('#quoteBuilder select').selectOption({ label: 'A green pool rescue' });

  await page.locator('#quoteArea').fill('   ');
  await page.locator('#quoteBuilder button[type=submit]').click();
  expect(await page.locator('#quoteArea').evaluate((input) => input.validationMessage)).not.toBe('');

  await page.locator('#quoteArea').fill('Fourways');
  const popupPromise = context.waitForEvent('page');
  await page.locator('#quoteBuilder button[type=submit]').click();
  const popup = await popupPromise;
  await popup.waitForURL(/wa\.me/);
  const url = new URL(popup.url());
  expect(url.pathname).toBe('/27836883238');
  expect(url.searchParams.get('text')).toContain('Green pool rescue');
  expect(url.searchParams.get('text')).toContain('Fourways');
});

test('service tabs work by click, keyboard and deep link', async ({ page }) => {
  await page.goto('/services.html#repairs');
  await expect(page.locator('#repairs')).toBeVisible();
  await expect(page.locator('#cleaning')).toBeHidden();
  await page.locator('#tab-repairs').press('ArrowRight');
  await expect(page.locator('#renovations')).toBeVisible();
  await page.locator('#tab-cleaning').click();
  await expect(page.locator('#cleaning')).toBeVisible();
});

test('before and after slider moves', async ({ page }) => {
  await page.goto('/index.html');
  const slider = page.locator('.ba').first();
  await slider.locator('.ba__range').fill('80');
  expect(await slider.evaluate((el) => el.style.getPropertyValue('--pos'))).toBe('80%');
});

test('theme choice survives a reload', async ({ page }) => {
  await page.goto('/index.html');
  const root = page.locator('html');
  const before = await root.getAttribute('data-theme');
  await page.locator('#themeToggle').click();
  const after = before === 'dark' ? 'light' : 'dark';
  await expect(root).toHaveAttribute('data-theme', after);
  await page.reload();
  await expect(root).toHaveAttribute('data-theme', after);
});

test('mobile menu opens and closes with Escape', async ({ page, isMobile }) => {
  test.skip(!isMobile, 'The menu button only shows on small screens');
  await page.goto('/index.html');
  const toggle = page.locator('#navToggle');
  await toggle.click();
  await expect(toggle).toHaveAttribute('aria-expanded', 'true');
  await expect(page.locator('#navLinks a').first()).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(toggle).toHaveAttribute('aria-expanded', 'false');
});
