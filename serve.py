"""Local browser roster editor. Run python serve.py and open the printed URL."""
import csv
import io
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
from touchline import plan
from match_sheet import render

DEFAULT = 'Comet,1,6\nRocket,1,6\nOrbit,1,6\nNova,1,6\nBlaze,1,6\nPixel,1,6\nDash,2,6\nScout,1,5'


def configuration(values):
    config = {key: int(values.get(key, [default])[0]) for key, default in
              [('on_field','5'), ('segments','6'), ('minutes_per_segment','5')]}
    rows = csv.reader(io.StringIO(values.get('roster', [''])[0]), strict=True)
    players = []
    for row in rows:
        if not row or not any(part.strip() for part in row):
            continue
        if len(row) not in (1, 3):
            raise ValueError('Each row needs a nickname, or nickname, first segment, last segment.')
        player = {'name': row[0].strip()}
        if len(row) == 3:
            player.update({'from': int(row[1]), 'through': int(row[2])})
        players.append(player)
    config['players'] = players
    return config


def page(body=None):
    values = parse_qs(body, keep_blank_values=True, max_num_fields=10) if body is not None else {}
    result, error = None, ''
    if body is not None:
        try:
            result = plan(configuration(values))
        except (ValueError, csv.Error) as exc:
            error = str(exc)
    def value(name, default):
        return escape(values.get(name, [default])[0], quote=True)
    form = ['<section class="editor"><h2>Edit your roster</h2>',
            '<p>Use nicknames. This local tool does not save rosters. Changing inputs recalculates the entire plan; past segments are not locked.</p>',
            '<form action="/" method="post">']
    for key, label, default in [('on_field','Players on field','5'),('segments','Segments','6'),('minutes_per_segment','Minutes per segment','5')]:
        form.append(f'<label>{label} <input name="{key}" type="number" min="1" max="120" required value="{value(key,default)}"></label>')
    form.append('<label for="roster">Roster: one player per line</label><p id="help">Nickname alone means available all match. Or enter nickname, first segment, last segment. Segment numbers start at 1. For a nickname containing a comma, use CSV quotes.</p>')
    form.append('<textarea id="roster" name="roster" rows="10" maxlength="20000" aria-describedby="help" required>' + value('roster',DEFAULT) + '</textarea>')
    form.append('<button type="submit">Build rotations</button></form>')
    if error:
        form.append('<p role="alert">Check your roster: ' + escape(error) + '</p>')
    form.append('</section>')
    document = render(result or {'rounds':[], 'minutes':{}, 'warnings':[]})
    style = '''<style>.editor{background:white;padding:24px;border-radius:10px;margin-bottom:24px}.editor label{display:block;font-weight:700;margin:14px 0 6px}.editor input,.editor textarea,.editor button{font:inherit;padding:10px}.editor textarea{width:100%}.editor input{max-width:100%}.editor button{background:#16342b;color:white;border:0;border-radius:6px;margin-top:14px}.editor :focus-visible{outline:3px solid #a97518;outline-offset:2px}@media print{.editor{display:none}}</style>'''
    return document.replace('</header>', '</header>' + style + ''.join(form), 1), bool(error)


class Handler(BaseHTTPRequestHandler):
    def send_page(self, body=None):
        try:
            document, invalid = page(body)
        except ValueError:
            self.send_error(400, 'Too many form fields')
            return
        data = document.encode('utf-8')
        self.send_response(400 if invalid else 200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path != '/':
            self.send_error(404)
            return
        self.send_page()

    def do_POST(self):
        if self.path != '/':
            self.send_error(404)
            return
        try:
            length = int(self.headers.get('Content-Length','0'))
            if not 0 < length <= 100000:
                raise ValueError()
            body = self.rfile.read(length).decode('utf-8')
        except (ValueError, UnicodeError):
            self.send_error(400, 'Invalid or oversized form')
            return
        self.send_page(body)

    def log_message(self, *args):
        pass


if __name__ == '__main__':
    server = HTTPServer(('127.0.0.1',8766), Handler)
    print('Touchline: http://127.0.0.1:8766 — Ctrl+C to stop', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
