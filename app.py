'''ThreatDesk: a single-node educational cyber incident reporting service.''' 
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import threading
import time
from collections import defaultdict, deque
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

ROOT = Path(__file__).parent
DB = os.environ.get('DATABASE_PATH', str(ROOT / 'data' / 'reports.db'))
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', '')
PUBLIC_ORIGIN = os.environ.get('PUBLIC_ORIGIN', 'http://localhost:8000').rstrip('/')
SECURE = PUBLIC_ORIGIN.startswith('https://')
CATEGORIES = {'Phishing', 'Suspicious website', 'Account compromise', 'Malware', 'Other'}
SEVERITIES = {'Low', 'Medium', 'High', 'Critical'}
STATUSES = {'Submitted', 'Under review', 'Resolved', 'Rejected'}
sessions = {}
buckets = defaultdict(deque)
lock = threading.Lock()


def connect():
    con = sqlite3.connect(DB, timeout=10)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    Path(DB).parent.mkdir(parents=True, exist_ok=True)
    with connect() as con:
        con.execute('PRAGMA journal_mode=WAL')
        con.executescript('''CREATE TABLE IF NOT EXISTS reports (
            id TEXT PRIMARY KEY, tracking_hash TEXT NOT NULL,
            title TEXT NOT NULL, category TEXT NOT NULL, severity TEXT NOT NULL,
            description TEXT NOT NULL, indicator TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Submitted', created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS audit (
            id INTEGER PRIMARY KEY, report_id TEXT NOT NULL,
            old_status TEXT NOT NULL, new_status TEXT NOT NULL, changed_at TEXT NOT NULL);''')


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def validate(data):
    fields = {'title': (5, 120), 'description': (20, 4000), 'indicator': (0, 500)}
    clean = {}
    if not isinstance(data, dict):
        raise ValueError('Send a JSON object.')
    for key, (minimum, maximum) in fields.items():
        value = data.get(key, '')
        if not isinstance(value, str) or not minimum <= len(value.strip()) <= maximum:
            raise ValueError(f'{key.capitalize()} must contain {minimum}–{maximum} characters.')
        clean[key] = value.strip()
    for key, allowed in [('category', CATEGORIES), ('severity', SEVERITIES)]:
        if not isinstance(data.get(key), str) or data[key] not in allowed:
            raise ValueError(f'Choose a valid {key}.')
        clean[key] = data[key]
    return clean


class Handler(BaseHTTPRequestHandler):
    server_version = 'ThreatDesk'

    def log_message(self, fmt, *args):
        # Do not put URLs, tracking secrets, passwords or submitted content in logs.
        return

    def respond(self, status, value, cookie=None):
        body = json.dumps(value).encode()
        self.send_response(status)
        self.security_headers()
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        if cookie:
            self.send_header('Set-Cookie', cookie)
        self.end_headers()
        self.wfile.write(body)

    def security_headers(self):
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'DENY')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Permissions-Policy', 'camera=(), microphone=(), geolocation=()')
        self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        if SECURE:
            self.send_header('Strict-Transport-Security', 'max-age=31536000')

    def limited(self, action, limit):
        key = (self.client_address[0], action)
        with lock:
            stamp = time.monotonic()
            # Bound memory and discard expired entries. Forwarded IP headers are ignored.
            for k in list(buckets):
                while buckets[k] and stamp - buckets[k][0] > 60:
                    buckets[k].popleft()
                if not buckets[k]:
                    del buckets[k]
            if key not in buckets and len(buckets) >= 10000:
                return True
            q = buckets[key]
            if len(q) >= limit:
                return True
            q.append(stamp)
            return False

    def session(self):
        try:
            cookie = SimpleCookie(self.headers.get('Cookie', ''))
            sid = cookie.get('session')
            token = sid.value if sid else ''
        except Exception:
            return None
        with lock:
            for k in list(sessions):
                if sessions[k]['expires'] < time.time():
                    del sessions[k]
            return sessions.get(token)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/health':
            try:
                with connect() as con:
                    con.execute('SELECT 1 FROM reports LIMIT 1')
                return self.respond(200, {'status': 'ok', 'version': '1.0.0'})
            except sqlite3.Error:
                return self.respond(503, {'error': 'Storage unavailable.'})
        if path == '/api/session':
            session = self.session()
            return self.respond(200, {'authenticated': bool(session), 'csrf': session['csrf'] if session else None})
        if path == '/api/reports':
            if not self.session():
                return self.respond(401, {'error': 'Sign in to review reports.'})
            with connect() as con:
                rows = con.execute('SELECT id,title,category,severity,description,indicator,status,created_at,updated_at FROM reports ORDER BY created_at DESC LIMIT 500').fetchall()
            return self.respond(200, {'reports': [dict(row) for row in rows]})
        files = {'/': ('index.html', 'text/html'), '/app.js': ('app.js', 'text/javascript'), '/style.css': ('style.css', 'text/css')}
        if path not in files:
            return self.respond(404, {'error': 'Not found.'})
        name, kind = files[path]
        body = (ROOT / 'web' / name).read_bytes()
        self.send_response(200)
        self.security_headers()
        self.send_header('Content-Type', kind + '; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            self.post()
        except (ValueError, json.JSONDecodeError, UnicodeDecodeError):
            self.respond(400, {'error': 'Invalid input or malformed JSON.'})
        except sqlite3.Error:
            self.respond(503, {'error': 'Storage unavailable. Please try again.'})

    def post(self):
        if self.headers.get('Origin') != PUBLIC_ORIGIN:
            return self.respond(403, {'error': 'Request origin is not allowed.'})
        if self.headers.get('Content-Type', '').split(';')[0] != 'application/json':
            return self.respond(415, {'error': 'Use application/json.'})
        length = int(self.headers.get('Content-Length', '0'))
        if not 0 < length <= 24000:
            return self.respond(413, {'error': 'Request body exceeds the allowed size.'})
        self.connection.settimeout(10)
        data = json.loads(self.rfile.read(length))
        if not isinstance(data, dict):
            return self.respond(400, {'error': 'Send a JSON object.'})
        path = urlsplit(self.path).path
        if path == '/api/login':
            if self.limited('login', 5):
                return self.respond(429, {'error': 'Too many login attempts. Try after one minute.'})
            password = data.get('password', '')
            if not isinstance(password, str) or not hmac.compare_digest(digest(password), digest(ADMIN_PASSWORD)):
                return self.respond(401, {'error': 'Incorrect administrator password.'})
            sid = secrets.token_urlsafe(32)
            csrf = secrets.token_urlsafe(24)
            with lock:
                if len(sessions) >= 1000:
                    sessions.clear()
                sessions[sid] = {'csrf': csrf, 'expires': time.time() + 3600}
            return self.respond(200, {'csrf': csrf}, f'session={sid}; HttpOnly; SameSite=Strict; Path=/; Max-Age=3600' + ('; Secure' if SECURE else ''))
        if path == '/api/reports':
            if self.limited('submit', 10):
                return self.respond(429, {'error': 'Submission limit reached. Try after one minute.'})
            try:
                clean = validate(data)
            except ValueError as exc:
                return self.respond(400, {'error': str(exc)})
            ref = 'TD-' + secrets.token_hex(6).upper()
            secret = secrets.token_urlsafe(24)
            stamp = now()
            with connect() as con:
                con.execute('INSERT INTO reports (id,tracking_hash,title,category,severity,description,indicator,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?,?)', (ref, digest(secret), clean['title'], clean['category'], clean['severity'], clean['description'], clean['indicator'], stamp, stamp))
            return self.respond(201, {'id': ref, 'tracking_key': secret, 'status': 'Submitted'})
        if path == '/api/track':
            if self.limited('track', 30):
                return self.respond(429, {'error': 'Tracking limit reached. Try after one minute.'})
            ref, key = data.get('id', ''), data.get('tracking_key', '')
            if not isinstance(ref, str) or not isinstance(key, str):
                return self.respond(400, {'error': 'Enter a reference and tracking key.'})
            with connect() as con:
                row = con.execute('SELECT id,status,category,created_at,updated_at,tracking_hash FROM reports WHERE id=?', (ref,)).fetchone()
            if row is None or not hmac.compare_digest(row['tracking_hash'], digest(key)):
                return self.respond(404, {'error': 'Report or tracking key not found.'})
            return self.respond(200, {k: row[k] for k in ['id', 'status', 'category', 'created_at', 'updated_at']})
        session = self.session()
        if not session:
            return self.respond(401, {'error': 'Administrator sign-in required.'})
        if not hmac.compare_digest(digest(self.headers.get('X-CSRF-Token', '')), digest(session['csrf'])):
            return self.respond(403, {'error': 'Refresh your administrator session.'})
        if path == '/api/logout':
            cookie = SimpleCookie(self.headers.get('Cookie', ''))
            with lock:
                sessions.pop(cookie['session'].value, None)
            return self.respond(200, {'ok': True}, 'session=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0')
        match = re.fullmatch(r'/api/reports/(TD-[A-F0-9]{12})/status', path)
        if match:
            status = data.get('status')
            if not isinstance(status, str) or status not in STATUSES:
                return self.respond(400, {'error': 'Choose a valid status.'})
            with connect() as con:
                row = con.execute('SELECT status FROM reports WHERE id=?', (match[1],)).fetchone()
                if row is None:
                    return self.respond(404, {'error': 'Report not found.'})
                stamp = now()
                con.execute('UPDATE reports SET status=?,updated_at=? WHERE id=?', (status, stamp, match[1]))
                con.execute('INSERT INTO audit (report_id,old_status,new_status,changed_at) VALUES (?,?,?,?)', (match[1], row['status'], status, stamp))
            return self.respond(200, {'status': status})
        return self.respond(404, {'error': 'Not found.'})


def main():
    if len(ADMIN_PASSWORD) < 16:
        raise SystemExit('Set ADMIN_PASSWORD to a unique password of at least 16 characters. Run scripts/setup.py.')
    origin = urlsplit(PUBLIC_ORIGIN)
    if origin.scheme not in ('http', 'https') or not origin.netloc or origin.path:
        raise SystemExit('PUBLIC_ORIGIN must be an http(s) origin without a path.')
    init_db()
    server = ThreadingHTTPServer((os.environ.get('BIND', '127.0.0.1'), int(os.environ.get('PORT', '8000'))), Handler)
    print('ThreatDesk listening. Press Ctrl+C to stop.', flush=True)
    server.serve_forever()


if __name__ == '__main__':
    main()
