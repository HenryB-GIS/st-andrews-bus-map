// Run the actual page in Chrome without contacting external services.
const assert = require('node:assert/strict');
const path = require('node:path');
const {chromium} = require('playwright-core');
const root = path.resolve(__dirname, '..');
const leaflet = path.dirname(require.resolve('leaflet'));
const origin = 'https://stops.test';
const files = new Set(['/index.html', '/style.css', '/app.js', '/data/stops.js']);

async function exercise(browser, failure, width) {
  const page = await browser.newPage({viewport: {width, height: 800}, reducedMotion:'reduce'});
  page.setDefaultTimeout(5000);
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.route('**/*', route => {
    const url = new URL(route.request().url());
    const name = url.pathname;
    if (url.origin === origin && files.has(name)) {
      if (failure === 'data' && name === '/data/stops.js') return route.abort();
      return route.fulfill({path:path.join(root, name.slice(1))});
    }
    if (url.hostname === 'unpkg.com' && ['leaflet.css','leaflet.js'].includes(path.basename(name))) {
      if (failure === 'leaflet') return route.abort();
      return route.fulfill({path:path.join(leaflet, path.basename(name)),
        headers:{'access-control-allow-origin':'*'}});
    }
    if (url.hostname === 'tile.openstreetmap.org' && failure !== 'tiles') {
      return route.fulfill({contentType:'image/svg+xml',
        body:'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"/>'});
    }
    return route.abort();
  });
  await page.goto(origin + '/index.html');
  const search = page.locator('#search');
  const status = page.locator('#map-status');
  const count = page.locator('#count');
  const buttons = page.locator('#stop-list button');
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
  assert.equal(await page.locator('#after-results').getAttribute('href'), 'data/stops.geojson');
  if (failure === 'data') {
    assert.ok(await search.isDisabled());
    assert.match(await status.innerText(), /archived data could not load/);
  } else {
    assert.match(await count.innerText(), /121 of 121/);
    await search.fill('no-such-stop');
    assert.match(await count.innerText(), /^0 of 121/);
    await search.fill(' 34343567 ');
    assert.match(await count.innerText(), /^1 of 121/);
    assert.match(await page.locator('#stop-list').innerText(), /Abbey Street/);
    if (failure === 'leaflet') {
      assert.match(await status.innerText(), /library could not load/);
      assert.equal(await buttons.count(), 0);
      assert.ok(await page.locator('#map').isHidden());
      assert.doesNotMatch(await count.innerText(), /on the map/);
    } else {
      assert.equal(await page.locator('.stop-dot').count(), 121);
      if (failure === 'tiles') assert.match(await status.innerText(), /tiles could not load/);
      await buttons.press('Enter');
      const popup = page.locator('.leaflet-popup-content');
      assert.match(await popup.innerText(), /34343567/);
      if (width <= 720) {
        const rect = await popup.boundingBox();
        assert.ok(rect && rect.y >= 0 && rect.y + rect.height <= 800);
        assert.equal(await page.evaluate(() => document.activeElement.id), 'back');
        await page.keyboard.press('Enter');
        assert.ok(await buttons.evaluate(el => document.activeElement === el));
      }
      await page.locator('#reset').click();
      assert.equal(await buttons.count(), 121);
      assert.equal(await search.inputValue(), '');
      // Leaflet may keep the closing popup in the DOM during its fade.
      await popup.waitFor({state:'detached'});
    }
  }
  assert.deepEqual(errors, []);
  console.log('Passed:', width, failure || 'normal');
  await page.close();
}

(async () => {
  const browser = await chromium.launch({channel:'chrome'});
  try {
    await exercise(browser, null, 1280);
    for (const failure of [null,'tiles','leaflet','data']) await exercise(browser, failure, 360);
  } finally { await browser.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
