import assert from 'node:assert/strict';

export async function verifyDesktop(page, { frontendUrl, inspectMedia }) {
  await page.goto(frontendUrl);
  assert.equal(await page.locator('h1').textContent(), 'Atlas Collections');
  assert.equal(await page.locator('.product-hero__body p').textContent(), 'Collections, observations and reference materials.');
  assert.equal(await page.locator('.product-hero').getAttribute('data-tone'), 'media');
  await inspectMedia();
  const grid = await page.locator('.entity-grid').evaluate(el => ({
    columns: getComputedStyle(el).gridTemplateColumns.split(' ').length,
    layout: document.querySelector('.entity-grid').classList.contains('grid') ? 'grid' : 'list'
  }));
  assert.equal(grid.columns, grid.layout === 'grid' ? 3 : 1);
  const entityActions = [];
  for (const id of [0, 7, 'gamma']) {
    const card = page.locator('[data-entity-id="' + id + '"]');
    assert.ok(await card.locator('.entity-meta').textContent());
    await card.getByTestId('inspect-entry').click();
    assert.equal(await page.locator('#selection').textContent(), String(id));
    entityActions.push(JSON.stringify(['collection', String(id)]));
    const image = card.locator('.entity-image');
    const bounds = await image.boundingBox();
    assert.ok(Math.abs(bounds.width / bounds.height - 16 / 9) < .01);
  }
  assert.equal(await page.locator('[data-entity-id="99"] [data-media-state="fallback"]').count(), 1);
  await page.getByRole('button', { name: 'Browse collections', exact: true }).click();
  await page.getByTestId('browse').waitFor();
  await inspectMedia();
  assert.equal(await page.locator('#business-unchanged').textContent(), 'true');
  await page.getByTestId('home').click();
  assert.equal(await page.locator('h1').textContent(), 'Atlas Collections');
  const path = await page.locator('.product-hero img').getAttribute('src');
  await page.route('**' + path, route => route.fulfill({ status: 200, contentType: 'image/jpeg', body: 'undecodable image' }));
  await page.reload();
  await page.waitForFunction(() => document.querySelector('.product-hero') && !document.querySelector('.product-hero img'));
  assert.equal(await page.locator('.product-hero').getAttribute('data-tone'), 'light');
  await page.waitForFunction(() => document.querySelectorAll('.entity-image[data-media-state="fallback"]').length === 4);
  await page.getByRole('button', { name: 'Browse collections', exact: true }).click();
  await page.getByTestId('browse').waitFor();
  await page.unroute('**' + path);
  await page.reload();
  await page.locator('.product-hero img').evaluate(img => img.decode());
  return { heroActions: ['overview'], entityActions, layout: grid.layout, missingFallback: true, brokenImageFallback: true };
}
