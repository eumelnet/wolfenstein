"""Assemble a static web page from the pinned GPL browser engine, without game data."""
import base64
import hashlib
import io
import json
from pathlib import Path
import runpy
import shutil
import tarfile
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
REV = '1797627b8faf4c6a8c0e0b7f5edbebb3cc79276f'
SHA256 = 'b3f16998b2235f50bc9af8bc37cf14fcb34003cc31d38cb1582b646021015380'
URL = f'https://codeload.github.com/wend3l/wolf3d-scriptable-port/tar.gz/{REV}'


def build():
    with urllib.request.urlopen(URL, timeout=60) as response:
        archive = response.read()
    if hashlib.sha256(archive).hexdigest() != SHA256:
        raise ValueError('Unexpected upstream archive checksum')
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(fileobj=io.BytesIO(archive)) as source:
            source.extractall(tmp, filter='data')
        upstream = Path(tmp) / f'wolf3d-scriptable-port-{REV}'
        tools = runpy.run_path(str(upstream / 'tools/build.py'))
        read, fill = tools['read'], tools['fill']
        shell = read('src/shell.html').replace("connect-src 'none'", "connect-src 'self'")
        shell = shell.replace('<title>', '<link rel="icon" href="data:,"><title>')
        shell = shell.replace('Wolf3D Scriptable Port', 'Wolfenstein 3D').replace('WOLF3D SCRIPTABLE PORT', 'WOLFENSTEIN 3D')
        body = read('src/page/body.html').replace('WOLF3D SCRIPTABLE PORT', 'WOLFENSTEIN 3D')
        body = body.replace('WOLFENSTEIN 3D - OFFLINE', 'BROWSER EDITION').replace('Start game', 'Spiel starten').replace('Choose floor', 'Level wählen')
        engine = '\n'.join('<script>\n' + read(f'src/engine/{name}.js') + '\n</script>' for name in tools['ENGINE_ORDER'])
        page = fill(shell, {
            'BODY': fill(body, {'VERSION': 'WL6', 'EDITION_LABEL': 'Wolfenstein 3D', 'EDITION_NOTE': 'DOS · Browser Edition'}),
            'STYLE': read('src/page/style.css'), 'SKIN_CSS': read('src/page/skin.css') + (ROOT / 'web.css').read_text(),
            'JQUERY': read('src/vendor/jquery-3.7.1.min.js'), 'ENGINE': engine, 'USER_FILES': '',
            'PALETTE': read('src/pocket/palette.js'), 'ART': read('src/pocket/art.js'),
            'SKINS_JSON': '{}', 'OPL_B64': base64.b64encode(read('src/opl/pocket_opl.wasm', 'rb')).decode(),
            'BUILD_INFO': json.dumps({'native': False, 'version': tools['VERSION']}),
            'POCKET': read('src/pocket/pocket.js'), 'WL6DATA': read('src/pocket/wl6data.js'),
            'BOOT': 'const dataNames = ' + json.dumps(tools['DATA_NAMES']) + ';\n' + (ROOT / 'web.js').read_text(),
        })
        DIST.mkdir(exist_ok=True)
        (DIST / 'index.html').write_text(page)
        for name in ('LICENSE', 'NOTICE.md'):
            shutil.copy(upstream / name, DIST)
        # Include corresponding sources, licenses and build instructions for the OPL module.
        (DIST / 'upstream.tar.gz').write_bytes(archive)
        with tarfile.open(DIST / 'web-source.tar.gz', 'w:gz') as out:
            for name in ('web.js', 'web.css', 'build.py', 'start.py'):
                out.add(ROOT / name, arcname=name)


if __name__ == '__main__':
    build()
