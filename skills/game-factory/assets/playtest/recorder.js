// Records voice, small pictures and pointed places while a person plays.
// The game may offer window.playtest = {freeze, resume, state, pick, targets}. All parts are optional.
(async () => {
  'use strict';
  const $ = id => document.getElementById(id);
  const config = await (await fetch('config')).json();
  const always = config.voice === 'always';
  const text = Object.assign({
    title: 'Play and talk',
    intro: always
      ? 'Say out loud what you like, what bothers you and what you expected. Press {key} to stop the game and point at something. Press {key} again to go on. Your voice and pictures of the game are saved on this computer only.'
      : 'Just play. When you want to say something, press {key}. The game stops and the microphone opens. Talk and point with the mouse. Press {key} again to go on. Your voice is only recorded in between. Everything is saved on this computer only.',
    go: 'Start recording and play', point: 'Point ({key})', mute: 'Mute microphone', unmute: 'Microphone is off',
    finish: 'Finish', hint: 'Click or circle something and say what you mean', note: 'Or type a note',
    undo: 'Undo', back: 'Back to the game ({key})', silent: 'I cannot hear you. Check the microphone.',
    noMic: 'No microphone. You can still point and type.', unsaved: 'Saving failed. Trying again.',
    done: 'Everything is saved. You can close this page.', unknown: 'Place in the picture',
    again: 'Click to play on',
  }, config.labels);
  const say = name => text[name].replaceAll('{key}', config.key);
  for (const id of ['again', 'title', 'intro', 'go', 'point', 'mute', 'finish', 'hint', 'undo', 'back']) $(id).textContent = say(id);
  $('stop').textContent = say('finish');
  $('note').placeholder = say('note');
  $('note').setAttribute('aria-label', say('note'));
  $('question').textContent = config.question;
  $('level').hidden = $('mute').hidden = !always;

  const frame = $('game'), shared = $('shared'), board = $('picture'), pen = board.getContext('2d');
  const embedded = config.capture !== 'window';
  let session, recorder, mic, zero = 0, running = false, busy = false, moment = null, moments = 0;
  let source, still, stroke = null, audioCount = 0, loudest = 0, quiet = 1, spoke = -Infinity, micProblem = '';
  const now = () => (performance.now() - zero) / 1000;
  const wait = ms => new Promise(done => setTimeout(done, ms));
  const inner = () => { try { return frame.contentWindow } catch { return null } };
  const game = () => (embedded && inner()?.playtest) || {};

  // ---- saving, strictly in order and repeated until it worked
  let queue = Promise.resolve();
  function send(path, body) {
    queue = queue.then(async () => {
      for (let pause = 300; ; pause = Math.min(pause * 2, 5000)) {
        try {
          const answer = await fetch(`api/${session}/${path}`, {method: 'POST', body});
          if (answer.ok) { show('unsaved', false); return }
          if (answer.status === 400) { console.error('Refused', path, await answer.text()); return }
        } catch { /* the server is away for a moment */ }
        show('unsaved', true);
        await wait(pause);
      }
    });
    return queue;
  }
  const log = (type, data = {}) => send('event', JSON.stringify({type, t: +now().toFixed(3), ...data}));
  const problems = new Set();
  function show(name, on) {
    on ? problems.add(name) : problems.delete(name);
    $('problem').textContent = $('trouble').textContent = [...problems].map(key => text[key] ? say(key) : key).join(' ');
  }

  // ---- asking the game. A fault in the game's part must never stop the recording.
  async function ask(name, ...values) {
    const part = game()[name];
    if (typeof part !== 'function') return undefined;
    try {
      return await Promise.race([part.apply(game(), values), wait(3000).then(() => { throw Error('no answer') })]);
    } catch (error) {
      log('adapter_error', {part: name, message: String(error?.message || error)});
      return undefined;
    }
  }

  // ---- pictures
  function largestCanvas() {
    const all = [...(inner()?.document.querySelectorAll('canvas') || [])];
    return all.sort((a, b) => b.width * b.height - a.width * a.height)[0];
  }
  async function openSource() {
    const video = embedded ? document.createElement('video') : shared;
    video.muted = true;
    if (config.capture === 'canvas') {
      for (let i = 0; i < 600 && !largestCanvas()?.width; i++) await wait(100);
      const canvas = largestCanvas();
      if (!canvas) throw Error('The game has no canvas. Use --capture tab.');
      video.srcObject = canvas.captureStream();
      video.from = canvas;
    } else {
      video.srcObject = await navigator.mediaDevices.getDisplayMedia({
        video: {frameRate: 30}, audio: false,
        ...(embedded ? {preferCurrentTab: true, selfBrowserSurface: 'include'} : {}),
      });
    }
    await video.play();
    return video;
  }
  // The part of the shared picture that shows the game.
  function crop() {
    if (config.capture !== 'tab') return [0, 0, source.videoWidth, source.videoHeight];
    const box = frame.getBoundingClientRect();
    const x = source.videoWidth / innerWidth, y = source.videoHeight / innerHeight;
    return [box.left * x, box.top * y, box.width * x, box.height * y];
  }
  // The stream runs a few pictures behind the game. After a stop, wait until it has caught up,
  // otherwise the picture shows an older place than the one the game answers for.
  async function newestPicture(stopped) {
    const probe = document.createElement('canvas');
    let before = '', same = performance.now();
    for (const begun = same; performance.now() - begun < (stopped ? 1200 : 300);) {
      const fresh = new Promise(done => source.requestVideoFrameCallback ? source.requestVideoFrameCallback(done) : done());
      await Promise.race([fresh, wait(60)]); // a motionless picture sends no new frame
      if (!stopped) return;
      draw(probe, 480);
      const picture = probe.toDataURL('image/png');
      if (picture !== before) { before = picture; same = performance.now() }
      else if (performance.now() - same > 250) return;
    }
  }
  function draw(target, width) {
    const [x, y, w, h] = crop();
    target.width = Math.round(Math.min(width, w));
    target.height = Math.round(target.width * h / w);
    target.getContext('2d').drawImage(source, x, y, w, h, 0, 0, target.width, target.height);
  }
  const jpeg = (canvas, quality) => new Promise(done => canvas.toBlob(done, 'image/jpeg', quality));
  const small = document.createElement('canvas');
  // Pictures and game states wait in memory. They are only kept around speech and pointing,
  // plus one every few seconds in case a quiet voice was missed.
  // Without a running microphone only the moments themselves count.
  let recent = [], kept = -Infinity;
  function keep() {
    for (const {t, picture, state} of recent) {
      if (picture) send(`frame?t=${Math.round(t * 1000)}`, picture);
      if (state) log('state', {t: +t.toFixed(3), state});
      kept = t;
    }
    recent = [];
  }
  async function timeline() {
    while (running) {
      const begun = performance.now();
      if (!moment && !busy) {
        // A new canvas appears when the game loads another page.
        if (source.from && !source.from.isConnected) source = await openSource();
        if (source.videoWidth) {
          const t = now();
          draw(small, 640);
          recent.push({t, picture: await jpeg(small, .7), state: await ask('state')});
        }
        recent = recent.filter(entry => now() - entry.t < 3);
        if (performance.now() - spoke < 1500) keep();
        else if (always && now() - kept > 5 && recent.length) { recent = recent.slice(-1); keep() }
      }
      await wait(Math.max(50, config.frameMs - (performance.now() - begun)));
    }
  }

  // ---- pointing
  let lockedOn = null;
  async function open() {
    if (!running || moment || busy) return;
    busy = true;
    const page = embedded ? inner()?.document : null;
    lockedOn = page?.pointerLockElement || null;
    const begun = now();
    voice(true);
    keep();
    const canStop = typeof game().freeze === 'function';
    const stopped = await ask('freeze');
    const frozen = canStop && stopped !== false;
    await newestPicture(frozen);
    still = document.createElement('canvas');
    draw(still, 4096);
    const state = await ask('state');
    page?.exitPointerLock?.();
    if (page?.fullscreenElement) await page.exitFullscreen().catch(() => {});
    moment = {id: ++moments, pins: []};
    log('moment', {id: moment.id, t: +begun.toFixed(3), frozen, state});
    send(`picture?name=moment-${String(moment.id).padStart(2, '0')}.jpg`, await jpeg(still, .92));
    $('note').value = '';
    $('pointing').hidden = false;
    paint();
    $('back').focus();
    busy = false;
  }
  async function close(backToGame = true) {
    if (!moment || busy) return;
    busy = true;
    paint();
    voice(false);
    const id = moment.id;
    log('moment_end', {moment: id, note: $('note').value.trim()});
    send(`picture?name=moment-${String(id).padStart(2, '0')}-marked.jpg`, await jpeg(board, .92));
    $('pointing').hidden = true;
    moment = null;
    await released(); // the closing key or click must not act in the game
    if (embedded && backToGame) {
      frame.focus();
      inner()?.focus();
      await captureMouse();
    }
    if (backToGame) await ask('resume');
    busy = false;
  }
  // The browser may refuse to capture the mouse again. The game then waits for one more click,
  // otherwise it would go on while the player cannot look around.
  async function captureMouse() {
    if (!lockedOn?.isConnected) return;
    const locked = async () => {
      try { await lockedOn.requestPointerLock() } catch { /* checked below */ }
      for (let i = 0; i < 10 && inner()?.document.pointerLockElement !== lockedOn; i++) await wait(50);
      return inner()?.document.pointerLockElement === lockedOn;
    };
    if (await locked()) return;
    $('again').hidden = false;
    let clicks = 0, caught = false;
    while (!caught && clicks++ < 3) {
      await new Promise(done => { $('again').onclick = done });
      frame.focus();
      caught = await locked();
    }
    $('again').hidden = true;
    log('mouse_refused', {clicks, caught});
  }
  function paint() {
    board.width = still.width;
    board.height = still.height;
    pen.drawImage(still, 0, 0);
    const size = Math.max(14, still.width / 60);
    pen.font = `700 ${size}px system-ui, sans-serif`;
    pen.textBaseline = 'middle';
    pen.lineJoin = 'round';
    for (const pin of stroke ? [...moment.pins, stroke] : moment.pins) {
      const at = ([x, y]) => [x * board.width, y * board.height];
      const [x, y] = at([pin.x, pin.y]);
      for (const [color, width] of [['#000', size / 2.5], ['#ffd34d', size / 5]]) {
        pen.strokeStyle = color;
        pen.lineWidth = width;
        pen.beginPath();
        if (pin.points) pin.points.forEach((point, i) => pen[i ? 'lineTo' : 'moveTo'](...at(point)));
        else { pen.moveTo(x - size, y); pen.lineTo(x + size, y); pen.moveTo(x, y - size); pen.lineTo(x, y + size) }
        pen.stroke();
      }
      if (!pin.n) continue;
      const label = String(pin.n) + (pin.name ? ` · ${pin.name}` : '');
      const wide = pen.measureText(label).width + size;
      const left = Math.min(x + size, board.width - wide - 2), top = Math.max(2, y - size * 2);
      pen.fillStyle = '#ffd34d';
      pen.fillRect(left, top, wide, size * 1.6);
      pen.fillStyle = '#1b1b1b';
      pen.fillText(label, left + size / 2, top + size * .85);
    }
  }
  const spot = event => {
    const box = board.getBoundingClientRect();
    const limit = value => Math.min(1, Math.max(0, value));
    return [limit((event.clientX - box.left) / box.width), limit((event.clientY - box.top) / box.height)];
  };
  board.addEventListener('pointerdown', event => {
    if (!moment || event.button) return;
    board.setPointerCapture(event.pointerId);
    const [x, y] = spot(event);
    stroke = {x, y, t: +now().toFixed(3), points: [[x, y]]};
  });
  board.addEventListener('pointermove', event => {
    if (!stroke) return;
    stroke.points.push(spot(event));
    paint();
  });
  board.addEventListener('pointerup', async () => {
    if (!stroke) return;
    const pin = stroke, xs = pin.points.map(p => p[0]), ys = pin.points.map(p => p[1]), owner = moment;
    stroke = null;
    const [left, right, top, bottom] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
    if (Math.max(right - left, bottom - top) < .012) delete pin.points;
    else {
      pin.x = (left + right) / 2;
      pin.y = (top + bottom) / 2;
      pin.points = pin.points.filter((_, i, all) => i % Math.ceil(all.length / 60) === 0).map(p => p.map(v => +v.toFixed(4)));
    }
    pin.n = Math.max(0, ...owner.pins.map(p => p.n)) + 1;
    owner.pins.push(pin);
    paint();
    const hit = await lookAt(pin);
    pin.name = hit ? String(hit.label || hit.object || '') : '';
    log('pin', {moment: owner.id, n: pin.n, t: pin.t, x: +pin.x.toFixed(4), y: +pin.y.toFixed(4), points: pin.points, hit});
    if (moment === owner) paint();
  });
  // The middle of a circle can show what stands behind the thing. So the answer also lists
  // everything found inside. It does not guess which one was meant.
  async function lookAt(pin) {
    const middle = await ask('pick', pin.x, pin.y);
    if (!pin.points || typeof game().pick !== 'function') return middle;
    const edge = pin.points.filter((_, i, all) => i % Math.ceil(all.length / 10) === 0);
    const found = new Map();
    for (const scale of [.3, .6, .85]) {
      for (const [x, y] of edge) {
        const hit = await ask('pick', pin.x + (x - pin.x) * scale, pin.y + (y - pin.y) * scale);
        const name = hit && String(hit.object || hit.label || '');
        if (name) found.set(name, (found.get(name) || 0) + 1);
      }
    }
    const circled = [...found].sort((a, b) => b[1] - a[1]).map(([name]) => name).slice(0, 8);
    return circled.length ? {...middle, circled} : middle;
  }
  board.addEventListener('pointercancel', () => { stroke = null; if (moment) paint() });
  function undo() {
    const pin = moment?.pins.pop();
    if (pin) { log('undo', {moment: moment.id, n: pin.n}); paint() }
  }

  // ---- keys, mouse and gamepad
  const held = new Set();
  function released() {
    return new Promise(done => {
      const end = performance.now() + 1500;
      (function look() { !held.size || performance.now() > end ? done() : setTimeout(look, 20) })();
    });
  }
  const toggle = () => moment ? close() : open();
  function listen(target) {
    target.addEventListener('keydown', event => {
      held.add(event.code);
      if (event.code !== config.key && event.key !== config.key) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      if (!event.repeat) toggle();
    }, true);
    target.addEventListener('keyup', event => {
      held.delete(event.code);
      if (event.code === config.key || event.key === config.key) event.stopImmediatePropagation();
    }, true);
    target.addEventListener('pointerdown', () => held.add('pointer'), true);
    target.addEventListener('pointerup', () => held.delete('pointer'), true);
    target.addEventListener('blur', () => held.clear());
  }
  listen(window);
  frame.addEventListener('load', () => { if (inner()?.document) listen(inner()) });
  $('pointing').addEventListener('keydown', event => {
    if (event.key === 'z' && event.ctrlKey && event.target !== $('note')) undo();
  });
  let padDown = false;
  setInterval(() => {
    if (config.padButton == null) return;
    const down = [...navigator.getGamepads()].some(pad => pad?.buttons[config.padButton]?.pressed);
    if (down && !padDown) toggle();
    padDown = down;
  }, 50);
  $('point').onclick = open;
  $('back').onclick = () => close();
  $('undo').onclick = undo;

  // ---- voice. A closed microphone records silence, so the clock keeps running.
  let closing, muted = false, opened = 0;
  function voice(on) {
    clearTimeout(closing);
    const set = () => mic?.getAudioTracks().forEach(track => { track.enabled = !muted && (on || always) });
    if (on) { opened = performance.now(); loudest = always ? loudest : 0; set() }
    else closing = setTimeout(set, 400); // the last word may still be on its way
    $('pointing').classList.toggle('listening', Boolean(mic) && !muted);
  }
  function meter(stream) {
    const context = new AudioContext(), analyser = context.createAnalyser(), data = new Float32Array(1024);
    analyser.fftSize = 1024;
    context.createMediaStreamSource(stream).connect(analyser);
    setInterval(() => {
      analyser.getFloatTimeDomainData(data);
      const volume = Math.max(...data.map(Math.abs));
      loudest = Math.max(loudest, volume);
      quiet = Math.min(volume, quiet) * 1.002 + 1e-5; // slowly follows the noise in the room
      if (volume > Math.max(.015, quiet * 4)) spoke = performance.now();
      for (const id of ['level', 'heard']) $(id).firstElementChild.style.width = `${Math.min(100, volume * 250)}%`;
      show('silent', !muted && (always || Boolean(moment)) && loudest < .02 && performance.now() - opened > 8000);
    }, 120);
  }
  $('mute').onclick = () => {
    const off = muted = !muted;
    mic?.getAudioTracks().forEach(track => { track.enabled = !off });
    $('mute').textContent = say(off ? 'unmute' : 'mute');
    $('mute').setAttribute('aria-pressed', String(off));
    log(off ? 'muted' : 'unmuted');
  };

  if (embedded) { frame.hidden = false; frame.src = '/' + config.entry }
  else shared.hidden = false;

  $('go').onclick = async () => {
    $('go').disabled = true;
    try {
      try {
        mic = await navigator.mediaDevices.getUserMedia({audio: {echoCancellation: true, noiseSuppression: true}});
      } catch (error) { micProblem = String(error?.name || error) }
      source = await openSource();
      session = (await (await fetch('api/start', {method: 'POST'})).json()).session;
      zero = performance.now();
      if (mic) {
        recorder = new MediaRecorder(mic, {mimeType: 'audio/webm;codecs=opus', audioBitsPerSecond: 64000});
        recorder.ondataavailable = event => { if (event.data.size) send(`audio?n=${audioCount++}`, event.data) };
        const begun = new Promise(done => { recorder.onstart = done });
        recorder.start(3000);
        await begun;
        zero = performance.now(); // all times count from the first recorded sound
        meter(mic);
        opened = zero;
        if (!always) mic.getAudioTracks().forEach(track => { track.enabled = false });
      }
    } catch (error) {
      show(String(error.message || error), true);
      $('go').disabled = false;
      return;
    }
    running = true;
    window.playtestSession = session;
    log('start', {question: config.question, build: config.build, capture: config.capture, voice: config.voice, key: config.key,
      parts: Object.keys(game()), microphone: mic ? 'on' : micProblem, screen: [innerWidth, innerHeight], agent: navigator.userAgent});
    show('noMic', !mic);
    $('start').hidden = true;
    for (const id of ['point', 'finish']) $(id).disabled = false;
    $('mute').disabled = !mic;
    if (embedded) { frame.focus(); inner()?.focus() }
    setInterval(() => { if (running) $('time').textContent = `${Math.floor(now() / 60)}:${String(Math.floor(now() % 60)).padStart(2, '0')}` }, 500);
    timeline();
  };
  // A captured mouse cannot reach the bar, so finishing is also offered while pointing.
  $('finish').onclick = $('stop').onclick = async () => {
    if (moment) await close(false);
    running = false;
    for (const id of ['point', 'finish', 'mute']) $(id).disabled = true;
    if (recorder) {
      const stopped = new Promise(done => { recorder.onstop = done });
      recorder.stop();
      await stopped;
      mic.getTracks().forEach(track => track.stop());
    }
    source?.srcObject?.getTracks().forEach(track => track.stop());
    await ask('freeze');
    await log('end');
    $('title').textContent = say('done');
    $('question').textContent = session;
    $('intro').textContent = '';
    $('go').hidden = true;
    $('start').hidden = false;
    window.playtestSaved = true;
  };
  window.addEventListener('beforeunload', event => { if (running) event.preventDefault() });

  // For the check before the first session. Run it from the console or a browser driver.
  window.playtestLookAt = lookAt;
  window.playtestSelfCheck = async () => {
    const own = game(), parts = ['freeze', 'resume', 'state', 'pick', 'targets'].filter(name => typeof own[name] === 'function');
    const result = {parts, targets: []};
    await own.freeze?.();
    const before = JSON.stringify(await own.state?.());
    for (const target of await own.targets?.() || []) {
      const hit = await own.pick?.(target.x, target.y);
      result.targets.push({expected: target.object, got: hit?.object ?? null, ok: hit?.object === target.object});
    }
    await wait(1000);
    result.stateUnchanged = before === JSON.stringify(await own.state?.());
    await own.resume?.();
    return result;
  };
})();
