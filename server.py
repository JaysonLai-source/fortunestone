"""
Fortune Stone - Local Management Server
Run: python server.py
Admin panel: http://localhost:8765/admin.html
Website preview: same server, root URL
"""
import http.server
import json
import os
import re
import urllib.parse
import email.parser
from pathlib import Path
from io import BytesIO
import mimetypes

mimetypes.add_type('image/webp', '.webp')

ROOT = Path(__file__).parent.resolve()

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        # Only set no-cache on data files and pages, allow image caching locally
        path = self.path.split('?')[0]
        if not any(path.lower().endswith(ext) for ext in ('.jpg','.jpeg','.png','.gif','.webp','.svg','.ico','.woff2','.woff')):
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
            self.send_header('Pragma', 'no-cache')
            self.send_header('Expires', '0')
        else:
            self.send_header('Cache-Control', 'public, max-age=3600')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        p = urllib.parse.urlparse(self.path)
        if p.path.startswith('/api/'):
            self.handle_api_get(p)
        else:
            super().do_GET()

    def send_error(self, code, message=None, explain=None):
        """Serve custom 404.html for 404 errors."""
        if code == 404:
            f404 = ROOT / '404.html'
            if f404.is_file():
                try:
                    content = f404.read_bytes()
                    self.send_response(404)
                    self.send_header('Content-Type', 'text/html; charset=utf-8')
                    self.send_header('Content-Length', len(content))
                    self.end_headers()
                    self.wfile.write(content)
                    return
                except OSError:
                    pass
        super().send_error(code, message, explain)

    def do_POST(self):
        p = urllib.parse.urlparse(self.path)
        if p.path.startswith('/api/'):
            self.handle_api_post(p)
        else:
            self.send_error(405, 'Method Not Allowed')

    def do_PUT(self):
        p = urllib.parse.urlparse(self.path)
        if p.path.startswith('/api/'):
            self.handle_api_put(p)
        else:
            self.send_error(405)

    def do_DELETE(self):
        p = urllib.parse.urlparse(self.path)
        if p.path.startswith('/api/'):
            self.handle_api_delete(p)
        else:
            self.send_error(405)

    def json(self, code, data):
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode())

    def safe_path(self, rel):
        """Prevent directory traversal"""
        target = (ROOT / rel).resolve()
        if not str(target).startswith(str(ROOT)):
            raise ValueError("Path traversal blocked")
        return target

    # ── GET API ──
    def handle_api_get(self, p):
        path = p.path
        qs = urllib.parse.parse_qs(p.query)

        if path == '/api/ping':
            return self.json(200, {'ok': True})

        # List images in a folder: /api/images?folder=images/products
        elif path == '/api/images':
            folder = qs.get('folder', [''])[0]
            if not folder:
                return self.json(400, {'error': '?folder= required'})
            try:
                target = self.safe_path(folder)
                if not target.is_dir():
                    return self.json(200, {'files': [], 'dirs': []})
                files = []
                dirs = []
                for f in sorted(target.iterdir()):
                    if f.is_dir():
                        # Skip hidden dirs
                        if not f.name.startswith('.'):
                            dirs.append({
                                'name': f.name,
                                'path': f'{folder}/{f.name}'
                            })
                    elif f.is_file() and f.suffix.lower() in ('.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg', '.avif'):
                        size = f.stat().st_size
                        files.append({
                            'name': f.name,
                            'path': f'{folder}/{f.name}',
                            'size': size,
                            'sizeKb': round(size / 1024, 1)
                        })
                return self.json(200, {'files': files, 'dirs': dirs})
            except ValueError as e:
                return self.json(403, {'error': str(e)})

        # Read a JSON data file: /api/data?file=data/products.json
        elif path == '/api/data':
            fname = qs.get('file', [''])[0]
            if not fname:
                return self.json(400, {'error': '?file= required'})
            try:
                target = self.safe_path(fname)
                if not target.is_file():
                    return self.json(404, {'error': 'File not found'})
                data = json.loads(target.read_text(encoding='utf-8'))
                return self.json(200, data)
            except ValueError as e:
                return self.json(403, {'error': str(e)})
            except json.JSONDecodeError:
                return self.json(500, {'error': 'Invalid JSON'})

        else:
            self.send_error(404)

    # ── POST API ──
    def handle_api_post(self, p):
        path = p.path

        if path == '/api/upload':
            qs = urllib.parse.parse_qs(p.query)
            folder = qs.get('folder', [''])[0]
            save_as = qs.get('name', [None])[0]  # optional: override filename
            if not folder:
                return self.json(400, {'error': '?folder= required'})

            content_type = self.headers.get('Content-Type', '')
            if 'multipart/form-data' not in content_type:
                return self.json(400, {'error': 'Use multipart/form-data'})

            # Parse multipart form data
            length = int(self.headers.get('Content-Length', 0))
            raw = self.rfile.read(length)

            # Extract boundary
            boundary_match = re.search(r'boundary=(.+)', content_type)
            if not boundary_match:
                return self.json(400, {'error': 'No boundary found'})
            boundary = boundary_match.group(1).strip('"')

            # Parse multipart manually (cgi removed in Python 3.13)
            # Wrap in proper multipart format for email parser
            msg = email.parser.BytesParser().parsebytes(
                b'Content-Type: multipart/form-data; boundary="' + boundary.encode() + b'"\r\n\r\n' + raw
            )

            filename = None
            filedata = None
            for part in msg.walk():
                cd = part.get('Content-Disposition', '')
                if 'filename=' in cd:
                    filename_match = re.search(r'filename="?([^";\r\n]+)"?', cd)
                    if filename_match:
                        filename = filename_match.group(1)
                        filedata = part.get_payload(decode=True)
                        break

            if not filename or filedata is None:
                return self.json(400, {'error': 'No file found in upload'})

            try:
                target_dir = self.safe_path(folder)
                target_dir.mkdir(parents=True, exist_ok=True)

                # Sanitize filename — use override name if provided
                safe_name = (save_as or filename).replace('\\', '/').split('/')[-1]
                # Keep alphanumeric, Chinese chars, common symbols
                safe_name = "".join(c for c in safe_name if c.isalnum() or '一' <= c <= '鿿' or c in '._- ()')
                if not safe_name:
                    return self.json(400, {'error': 'Invalid filename'})

                dest = target_dir / safe_name
                dest.write_bytes(filedata)

                return self.json(200, {
                    'ok': True,
                    'name': safe_name,
                    'path': f'{folder}/{safe_name}'
                })
            except ValueError as e:
                return self.json(403, {'error': str(e)})

        else:
            self.send_error(404)

    # ── PUT API ──
    def handle_api_put(self, p):
        path = p.path

        # Write JSON: PUT /api/data?file=data/products.json
        if path == '/api/data':
            qs = urllib.parse.parse_qs(p.query)
            fname = qs.get('file', [''])[0]
            if not fname:
                return self.json(400, {'error': '?file= required'})

            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length).decode('utf-8') if length > 0 else ''
            try:
                data = json.loads(body)
                target = self.safe_path(fname)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
                return self.json(200, {'ok': True, 'file': fname})
            except ValueError as e:
                return self.json(403, {'error': str(e)})
            except json.JSONDecodeError:
                return self.json(400, {'error': 'Invalid JSON body'})

        else:
            self.send_error(404)

    # ── DELETE API ──
    def handle_api_delete(self, p):
        path = p.path

        # Delete file: DELETE /api/file?path=images/products/old.jpg
        if path == '/api/file':
            qs = urllib.parse.parse_qs(p.query)
            fpath = qs.get('path', [''])[0]
            if not fpath:
                return self.json(400, {'error': '?path= required'})
            try:
                target = self.safe_path(fpath)
                if target.is_file():
                    target.unlink()
                    return self.json(200, {'ok': True})
                return self.json(404, {'error': 'File not found'})
            except ValueError as e:
                return self.json(403, {'error': str(e)})

        else:
            self.send_error(404)

    def log_message(self, format, *args):
        # Quieter logging
        if '/api/' in str(args[0]):
            print(f"[API] {args[0]}")
        else:
            pass  # silence static file requests


if __name__ == '__main__':
    PORT = 8765
    print(f"""
╔══════════════════════════════════════════╗
║   Fortune Stone - Local Server          ║
╠══════════════════════════════════════════╣
║  Website:    http://localhost:{PORT}       ║
║  Admin:      http://localhost:{PORT}/admin.html  ║
║  Press Ctrl+C to stop                   ║
╚══════════════════════════════════════════╝
""")
    http.server.HTTPServer(('0.0.0.0', PORT), Handler).serve_forever()
