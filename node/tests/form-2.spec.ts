import { test, expect } from '@playwright/test';

for (let i = 0; i < 10; i++) {
  test(`login 2-${i}`, async ({ page }) => {
    await page.goto('/');
    await page.locator('#email').fill(`u${i}@example.com`);
    await page.locator('#password').fill('secret');
    await page.locator('#submit').click();
    await expect(page.locator('#greeting')).toHaveText(`Hello, u${i}@example.com`);
    await expect(page.locator('#rows tr')).toHaveCount(1000);
  });
}
