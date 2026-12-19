from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent
DATA = Path(os.environ.get('WOLF_DATA', ROOT.parent / 'WOLF'))
FILES = ('AUDIOHED', 'AUDIOT', 'GAMEMAPS', 'MAPHEAD', 'VGADICT', 'VGAGRAPH', 'VGAHEAD', 'VSWAP')
routes = {f'/data/{name}.WL6': DATA / f'{name}.WL6' for name in FILES}
routes.update({'/' + name: ROOT / 'dist' / name for name in ('index.html', 'LICENSE', 'NOTICE.md', 'upstream.tar.gz', 'web-source.tar.gz')})
routes['/'] = routes['/index.html']


class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        return str(routes.get(path.split('?')[0], ROOT / 'dist/.missing'))


if __name__ == '__main__':
    if not routes['/'].is_file():
        from build import build
        build()
    port = int(os.getenv('PORT', '8081'))
    with ThreadingHTTPServer(('127.0.0.1', port), Handler) as server:
        print(f'Wolfenstein 3D: http://127.0.0.1:{port}/', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
