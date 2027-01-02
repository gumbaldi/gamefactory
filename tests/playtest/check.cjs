// Drives the recorder with real keys and clicks. Usage: node check.cjs URL action|cards
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const assert = require('node:assert/strict');

async function checkLive(page, url) {
  await page.route('**/index.html', route => route.fulfill({contentType: 'text/html',
    body: '<canvas hidden width="4096" height="4096"></canvas><iframe src="/index.html?nested"></iframe>'}));
  await page.goto(url);
  await page.waitForFunction(() => document.querySelector('#game').contentDocument
    ?.querySelector('iframe')?.contentWindow.playtest);
  const game = page.frames().find(frame => frame.url().endsWith('?nested'));
  await game.evaluate(() => {
    window.unwanted = [];
    window.variant = 'training';
    window.playtest = {
      state: () => ({build: 'loaded-42', variant}),
      freeze() { if (variant === 'training') return false; throw Error('cannot pause') },
      pick() { unwanted.push('pick') },
      resume() { unwanted.push('resume') },
    };
  });
  await page.click('#go');
  await page.waitForFunction(() => window.playtestSession, null, {timeout: 8000});
  assert.equal(await page.evaluate(() => !!window.beep), false, 'microphone requested');
  for (const variant of ['training', 'race']) {
    await game.evaluate(value => { window.variant = value; window.focus() }, variant);
    await page.keyboard.press('F8');
    await page.waitForSelector('#pointing:not([hidden])', {timeout: 5000});
    assert.match(await page.textContent('#hint'), /Picture only/);
    await page.click('#picture');
    await page.fill('#note', 'Keep this');
    await page.click('#back');
    await page.waitForSelector('#pointing', {state: 'hidden'});
  }
  await page.click('#finish');
  await page.waitForFunction(() => window.playtestSaved);
  assert.deepEqual(await game.evaluate(() => window.unwanted), []);
  await page.click('#intro a');
  await page.waitForSelector('article');
  const labels = await page.locator('article small').allTextContents();
  assert.equal(labels.length, 2);
  assert.match(labels[0], /loaded-42 · training/);
  assert.match(labels[1], /loaded-42 · race/);
  assert.equal(await page.locator('article button').count(), 0);
}

(async () => {
  const [url, kind] = process.argv.slice(2);
  const browser = await chromium.launch({headless: !process.env.HEADED, channel: process.env.PLAYWRIGHT_CHANNEL || undefined, args: [
    '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required',
    '--auto-accept-this-tab-capture']});
  const out = {};
  try {
    const page = await browser.newPage({viewport: {width: 1280, height: 760}});
    out.errors = [];
    let pictures = 0;
    page.on('request', request => { if (request.url().includes('/frame?')) pictures++ });
    page.on('pageerror', error => out.errors.push(error.message));
    // Replace the microphone by a source that beeps on request, to measure the clock.
    await page.addInitScript(() => {
      if (window.top !== window) return;
      navigator.mediaDevices.getUserMedia = async () => {
        const context = new AudioContext(), gain = context.createGain(), tone = context.createOscillator();
        const target = context.createMediaStreamDestination();
        tone.frequency.value = 880; gain.gain.value = 0;
        tone.connect(gain).connect(target); tone.start();
        window.beep = () => { gain.gain.value = .8; setTimeout(() => { gain.gain.value = 0 }, 120) };
        return target.stream;
      };
    });
    if (kind === 'live') {
      await checkLive(page, url);
      assert.deepEqual(out.errors, []);
      return;
    }
    await page.goto(url);
    await page.click('#go');
    await page.waitForFunction(() => window.playtestSession, null, {timeout: 8000});
    const game = page.frames().find(frame => frame !== page.mainFrame());
    await page.waitForTimeout(1500);
    if (kind === 'action') {
      await page.mouse.click(640, 400); // captures the mouse, no shot
      out.locked = await game.evaluate(() => !!document.pointerLockElement);
      await page.keyboard.down('KeyW');
    }
    const world = () => game.evaluate(() => ({...world}));
    const picks = [];
    for (let round = 0; round < 3; round++) {
      await page.waitForTimeout(400 + round * 170);
      await page.keyboard.press('F8');
      await page.waitForSelector('#pointing:not([hidden])');
      const before = await world();
      const target = await game.evaluate(kind => kind === 'action' ? window.playtest.targets()[0] : (() => {
        const box = document.querySelector('#owl').getBoundingClientRect();
        return {object: 'owl', x: (box.left + box.width / 2) / innerWidth, y: (box.top + 30) / innerHeight};
      })(), kind);
      const area = await page.locator('#picture').boundingBox();
      out.fits = out.fits !== false && area.x >= 0 && area.x + area.width <= 1280 && area.y + area.height <= 760;
      await page.evaluate(() => window.beep());
      await page.mouse.click(area.x + target.x * area.width, area.y + target.y * area.height);
      await page.mouse.move(area.x + 60, area.y + 60);
      await page.mouse.down();
      await page.mouse.move(area.x + 160, area.y + 90, {steps: 5});
      await page.mouse.move(area.x + 100, area.y + 190, {steps: 5});
      await page.mouse.up();
      await page.waitForTimeout(250);
      if (round === 1) await page.fill('#note', 'typed remark');
      if (round === 2) await page.click('#undo');
      const during = await world();
      // Browsers sometimes refuse to capture the mouse again. The game must wait for a click then.
      if (round === 1 && kind === 'action') await game.evaluate(() => {
        const original = Element.prototype.requestPointerLock;
        Element.prototype.requestPointerLock = async function () {
          Element.prototype.requestPointerLock = original;
          throw new DOMException('refused', 'SecurityError');
        };
      });
      if (round === 1) await page.click('#back'); else await page.keyboard.press('F8');
      if (round === 1 && kind === 'action') {
        await page.waitForSelector('#again:not([hidden])', {timeout: 5000});
        out.waited = (await world()).frozen;
        await page.mouse.click(640, 400);
        await page.waitForSelector('#again', {state: 'hidden', timeout: 5000});
        out.captured = await game.evaluate(() => !!document.pointerLockElement);
      }
      await page.waitForSelector('#pointing', {state: 'hidden'});
      await page.waitForTimeout(200);
      const after = await world();
      picks.push({target: target.object, untouched: JSON.stringify(before) === JSON.stringify(during),
        shots: after.shots, plays: after.plays, resumed: after.frozen === false, moved: after.tick > during.tick});
    }
    out.picks = picks;
    // Something said during play must not be recorded unless the microphone runs all the time.
    await page.waitForTimeout(900);
    await page.evaluate(() => window.beep());
    await page.waitForTimeout(600);
    // Pictures are only kept around speech and pointing. Silence leaves one every five seconds.
    if (kind === 'cards') {
      await page.waitForTimeout(2500);
      const start = pictures;
      await page.waitForTimeout(6000);
      out.silentPictures = pictures - start;
      await page.evaluate(() => window.beep());
      await page.waitForTimeout(1500);
      out.spokenPictures = pictures - start - out.silentPictures;
    }
    if (kind === 'action') out.selfCheck = await page.evaluate(() => window.playtestSelfCheck());
    await page.keyboard.press('F8');
    await page.click('#stop');
    await page.waitForFunction(() => window.playtestSaved, null, {timeout: 20000});
    out.session = await page.evaluate(() => window.playtestSession);
    // Read the color under the pointed place from the saved picture and the beeps from the recording.
    out.colors = await page.evaluate(async session => {
      const lines = (await (await fetch(`sessions/${session}/events.jsonl`)).text()).trim().split('\n').map(JSON.parse);
      const result = [];
      for (const pin of lines.filter(line => line.type === 'pin' && !line.points)) {
        const image = await createImageBitmap(await (await fetch(`sessions/${session}/moment-0${pin.moment}.jpg`)).blob());
        const pen = Object.assign(document.createElement('canvas'), {width: image.width, height: image.height}).getContext('2d');
        pen.drawImage(image, 0, 0);
        result.push([...pen.getImageData(pin.x * image.width, pin.y * image.height, 1, 1).data].slice(0, 3));
      }
      return result;
    }, out.session);
    out.beeps = await page.evaluate(async session => {
      const lines = (await (await fetch(`sessions/${session}/events.jsonl`)).text()).trim().split('\n').map(JSON.parse);
      const data = await (await fetch(`sessions/${session}/audio.webm`)).arrayBuffer();
      const sound = (await new OfflineAudioContext(1, 1, 16000).decodeAudioData(data)).getChannelData(0);
      const starts = [];
      for (let i = 0, quiet = 0; i < sound.length; i++) {
        if (Math.abs(sound[i]) > .1) { if (quiet > 4000 || !starts.length) starts.push(i / 16000); quiet = 0 } else quiet++;
      }
      const pins = lines.filter(line => line.type === 'pin' && !line.points);
      return {count: starts.length, lag: pins.map((pin, i) => +(starts[i] - pin.t).toFixed(3))};
    }, out.session);
  } finally { await browser.close() }
  const wrong = [];
  const expect = (what, right) => { if (!right) wrong.push(what) };
  expect('page errors', !out.errors.length);
  expect('picture cut off', out.fits);
  expect('input reached the game', out.picks.every(pick => !pick.shots && !pick.plays && pick.untouched));
  expect('picture shows another moment', out.colors.length === 3 && out.colors.every(([r, g, b]) => kind === 'action' ? r > 150 && g < 80 : b > 200 && r < 80));
  expect('sound and clicks apart', out.beeps.lag.every(lag => Math.abs(lag) < .3));
  expect('wrong sounds recorded', out.beeps.count === (kind === 'action' ? 3 : 5));
  if (kind === 'action') {
    expect('mouse lost after pointing', out.waited && out.captured);
    expect('game did not go on', out.picks.every(pick => pick.resumed && pick.moved));
    expect('self check', out.selfCheck.stateUnchanged && out.selfCheck.targets.every(target => target.ok));
  } else expect('pictures not thinned', out.silentPictures <= 2 && out.spokenPictures >= 3);
  console.log(JSON.stringify({wrong, ...out}));
  if (wrong.length) process.exitCode = 1;
})().catch(error => { console.error(error); process.exit(1) });
