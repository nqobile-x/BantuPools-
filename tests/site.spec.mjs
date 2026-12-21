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
  await page.locator('#quoteBuilder button[value=whatsapp]').click();
  expect(await page.locator('#quoteArea').evaluate((input) => input.validationMessage)).not.toBe('');

  await page.locator('#quoteArea').fill('Fourways');
  const popupPromise = context.waitForEvent('page');
  await page.locator('#quoteArea').press('Enter');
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

/* ---------- Home page: hero, picker, quote by email, floating button ---------- */

const message = (href) => new URL(href).searchParams.get('text');

test('hero opens green with the headline, photo button and a fast first image', async ({ page }) => {
  await page.goto('/index.html');
  await expect(page.locator('h1')).toHaveText(/Hail on Friday\.\s+Green by Sunday\.\s+Sorted by us\./);

  const cta = page.locator('.hero__actions a');
  await expect(cta).toHaveText(/Send a photo of your pool/);
  await expect(cta).toHaveAttribute('href', /^https:\/\/wa\.me\/27836883238\?text=/);
  expect(message(await cta.getAttribute('href'))).toContain('photo of my pool');
  await expect(cta).toBeInViewport();

  const before = page.locator('.hero img:not(.ba__after)');
  await expect(before).toHaveAttribute('src', /pool-before/);
  await expect(before).toHaveAttribute('fetchpriority', 'high');
  await expect(page.locator('.hero img[loading=lazy]')).toHaveCount(0);
  const preload = page.locator('link[rel=preload][as=image]');
  await expect(preload).toHaveAttribute('imagesrcset', await before.getAttribute('srcset'));
  await expect(preload).toHaveAttribute('imagesizes', await before.getAttribute('sizes'));
  await expect(page.locator('.hero__caption')).toContainText('Illustrative');
});

test('hero wipe runs once, stops when touched, and respects reduced motion', async ({ page }) => {
  const wipes = () => page.locator('.ba--hero').evaluate((el) =>
    el.getAnimations().filter((a) => a.animationName === 'hero-wipe').length);

  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await page.goto('/index.html');
  expect(await wipes()).toBe(1);
  await page.locator('.ba--hero .ba__range').fill('80');
  expect(await wipes()).toBe(0);
  expect(await page.locator('.ba--hero .ba__after').evaluate((el) => getComputedStyle(el).clipPath))
    .toBe('inset(0px 20% 0px 0px)');

  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.reload();
  expect(await wipes()).toBe(0);
});

test('scrolling from the hero photo leaves the divider where it was', async ({ page, context, isMobile }) => {
  test.skip(!isMobile, 'Needs a touch screen');
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/index.html');
  const range = page.locator('.ba--hero .ba__range');
  const box = await range.boundingBox();
  const session = await context.newCDPSession(page);
  const touch = (type, x, y) => session.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }] });
  const swipe = async (dx, dy) => {
    const x = box.x + box.width * 0.25;
    const y = box.y + box.height * 0.6;
    await touch('touchStart', x, y);
    for (let step = 1; step <= 10; step++) await touch('touchMove', x + (dx * step) / 10, y + (dy * step) / 10);
    await touch('touchEnd');
  };

  await swipe(0, -200);
  await expect.poll(() => page.evaluate(() => window.scrollY)).toBeGreaterThan(50);
  await expect(range).toHaveValue('50');

  await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'instant' }));
  await swipe(120, 0);
  await expect.poll(async () => Number(await range.inputValue())).toBeGreaterThan(50);
});

test('"How green is it?" offers three keyboard-reachable WhatsApp links', async ({ page }) => {
  await page.goto('/index.html');
  const cards = page.locator('#how-green .green-card');
  await expect(cards).toHaveCount(3);

  for (const [index, name, phrase] of [[0, 'Light green', 'light green'], [1, 'Dark green', 'dark green'], [2, 'Swamp', 'a swamp']]) {
    const card = page.getByRole('link', { name: new RegExp(`^${name}.*Opens WhatsApp`) });
    await expect(card).toHaveCount(1);
    const href = await cards.nth(index).getAttribute('href');
    expect(href).toMatch(/^https:\/\/wa\.me\/27836883238\?text=/);
    expect(message(href)).toContain(`my pool is ${phrase}`);
  }

  await cards.first().focus();
  await page.keyboard.press('Tab');
  await expect(cards.nth(1)).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(cards.nth(2)).toBeFocused();

  await page.locator('#how-green a[href="green-pool-cleaning-johannesburg.html"]').click();
  await expect(page).toHaveURL(/green-pool-cleaning-johannesburg\.html$/);
});

test.describe('without JavaScript', () => {
  test.use({ javaScriptEnabled: false });

  test('the hero, picker and both quote links still work', async ({ page }) => {
    await page.goto('/index.html');
    await expect(page.locator('h1')).toBeVisible();
    await expect(page.locator('.hero__actions a')).toBeVisible();
    await expect(page.locator('.hero img').first()).toBeVisible();
    await expect(page.locator('.ba--hero .ba__range')).toBeHidden();
    await expect(page.locator('#how-green .green-card')).toHaveCount(3);
    await expect(page.locator('#quoteArea')).toBeHidden();
    await expect(page.locator('#quoteBuilder a[href^="https://wa.me/"]')).toBeVisible();
    await expect(page.locator('#quoteBuilder a[href^="mailto:bantupools@gmail.com"]')).toBeVisible();
  });
});

test('"Email instead" opens a draft with the same service and area', async ({ page, context }) => {
  // Chromium reports the mailto: navigation here even though no mail app opens.
  const session = await context.newCDPSession(page);
  await session.send('Page.enable');
  const drafts = [];
  session.on('Page.frameRequestedNavigation', (event) => {
    if (event.url.startsWith('mailto:')) drafts.push(event.url);
  });

  await page.goto('/index.html');
  await page.locator('#quoteBuilder select').selectOption({ label: 'A green pool rescue' });
  const email = page.getByRole('button', { name: 'Email instead' });
  await email.click();
  expect(await page.locator('#quoteArea').evaluate((input) => input.validationMessage)).not.toBe('');
  expect(drafts).toEqual([]);

  await page.locator('#quoteArea').fill('Fourways & Lonehill');
  await email.click();
  await expect.poll(() => drafts.length).toBe(1);
  const draft = new URL(drafts[0]);
  expect(draft.pathname).toBe('bantupools@gmail.com');
  expect(draft.searchParams.get('subject')).toBe('Quote request: Green pool rescue in Fourways & Lonehill');
  expect(draft.searchParams.get('body')).toContain('Green pool rescue');
  expect(draft.searchParams.get('body')).toContain('Fourways & Lonehill');
  expect(context.pages()).toHaveLength(1);
});

test('floating WhatsApp button does not cover the quote form on phones', async ({ page, isMobile }) => {
  test.skip(!isMobile, 'The button only steps aside on small screens');
  await page.goto('/index.html');
  await page.locator('#quoteBuilder button[value=email]').scrollIntoViewIfNeeded();
  await expect(page.locator('.fab')).toBeHidden();
  await page.locator('#faq').scrollIntoViewIfNeeded();
  await expect(page.locator('.fab')).toBeVisible();
});

test('links to home page sections point at ids that exist', async ({ page }) => {
  await page.goto('/index.html');
  const ids = await page.locator('[id]').evaluateAll((items) => items.map((item) => item.id));
  for (const file of pages) {
    await page.goto(`/${file}`, { waitUntil: 'domcontentloaded' });
    const targets = await page.locator('a[href^="index.html#"]')
      .evaluateAll((links) => links.map((link) => link.getAttribute('href').split('#')[1]));
    expect(targets.filter((id) => !ids.includes(id)), file).toEqual([]);
  }
});
