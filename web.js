// SPDX-License-Identifier: GPL-2.0-or-later
// Browser bootstrap for Wolf3D Browser and the Scriptable port's WL6 reader.
const names = dataNames.map(name => name + '.WL6');
const message = document.getElementById('bootMsg');
const splash = document.getElementById('bootSplash');

async function loadFiles(read) {
  return Object.fromEntries(await Promise.all(names.map(async name => {
    const file = await read(name);
    if (!file || file.ok === false) throw new Error(`${name} fehlt`);
    const bytes = new Uint8Array(await file.arrayBuffer());
    if (!bytes.length || bytes.length > 8000000) throw new Error(`${name}: ungültige Größe`);
    return [name, bytes];
  })));
}

async function start(files) {
  // The 159-entry WL6 release has extra menu pictures before the episodes
  // and a different number of intermission glyphs before the HUD.
  const head = files['VGAHEAD.WL6'];
  const graph = new DataView(files['VGAGRAPH.WL6'].buffer);
  const size = i => graph.getUint32(head[3*i] | head[3*i+1] << 8 | head[3*i+2] << 16, true);
  if (head.length === 159 * 3 && size(95) === 320 * 40 && size(96) === 320 * 200) {
    Object.assign(PocketData.PICS.WL6, {
      options: 21, cursor: 22, episodes: [41, 42, 43, 44, 45, 46],
      status: 95, title: 96, credits: 98, weapons: [100, 101, 102, 103],
      keys: [104, 105, 106], digits: Array.from({length: 11}, (_, i) => 107 + i),
      faces: [118, 121, 124, 127, 130, 133, 136, 139], loading: 143,
    });
  }
  classic = await PocketData.build(files, text => { message.textContent = text; });
  if (!Object.keys(classic.sprites).length) throw new Error('VSWAP.WL6: inkompatibler Sprite-Satz');
  Pocket.boot();
  if (!Pocket.status().classic) throw new Error('Die Level konnten nicht geladen werden.');
  DosUI.boot();
  document.getElementById('levels').textContent = 'Level wählen';
  document.getElementById('dosMenu').textContent = 'Optionen';
  document.getElementById('splashOptions').textContent = 'Optionen';
  Wolf.Game.bindControl('attack', ['X', 'CTRL']);
  const fullscreen = document.getElementById('import');
  fullscreen.textContent = 'Vollbild';
  fullscreen.disabled = false;
  fullscreen.hidden = !document.fullscreenEnabled;
  fullscreen.onclick = async () => {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen();
    fullscreen.blur();
  };
  document.querySelector('.foot').textContent = 'Pfeile: bewegen und drehen · X: feuern · Leertaste: benutzen · Umschalt: rennen · Z: seitwärts · 1–4: Waffe · P: Pause';
  window.PocketReady = true;
  splash.remove();
}

function chooseFiles(error) {
  window.PocketReady = true; // Stop the upstream loading timeout while the user chooses files.
  const input = document.createElement('input');
  input.type = 'file';
  input.multiple = true;
  input.accept = '.wl6';
  input.onchange = async () => {
    const selected = new Map(Array.from(input.files, file => [file.name.toUpperCase(), file]));
    input.disabled = true;
    try {
      await start(await loadFiles(name => selected.get(name)));
    } catch (err) { chooseFiles(err); }
  };
  const text = document.createElement('p');
  text.textContent = `${error.message}. Wähle die acht WL6-Dateien aus deinem WOLF-Ordner. Die Dateien bleiben im Browser.`;
  message.replaceChildren(text, input);
}

loadFiles(name => fetch('data/' + name)).then(start).catch(chooseFiles);
