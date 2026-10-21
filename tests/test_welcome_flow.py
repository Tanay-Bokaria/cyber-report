import http.client
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest

spec = importlib.util.spec_from_file_location('app', Path(__file__).resolve().parents[1] / 'app.py')
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


class WelcomeFlowVerificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        app.DB = cls.tmp.name + '/test.db'
        app.ADMIN_PASSWORD = 'unit-test-password-long-enough'
        app.PUBLIC_ORIGIN = 'http://localhost:8000'
        app.init_db()
        cls.server = app.ThreadingHTTPServer(('127.0.0.1', 0), app.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
        try:
            cls.tmp.cleanup()
        except Exception:
            pass

    def setUp(self):
        app.buckets.clear()
        app.sessions.clear()
        with app.connect() as con:
            con.execute('DELETE FROM reports')
            con.execute('DELETE FROM audit')

    def req(self, path, data=None, headers=None, method=None):
        h = {'Origin': app.PUBLIC_ORIGIN, 'Content-Type': 'application/json'}
        h.update(headers or {})
        conn = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=5)
        conn.request(method or ('GET' if data is None else 'POST'), path, body=None if data is None else json.dumps(data), headers=h)
        r = conn.getresponse()
        raw = r.read()
        hdr = dict(r.getheaders())
        conn.close()
        return r.status, json.loads(raw) if 'application/json' in hdr.get('Content-Type', '') else raw.decode(), hdr

    # 1. Frontend structure verification
    def test_welcome_html_structure(self):
        html = (Path(app.ROOT) / 'web/index.html').read_text(encoding='utf-8')
        self.assertIn('id="welcome"', html)
        self.assertIn('Continue as Guest', html)
        self.assertIn('Admin Login', html)
        self.assertIn('Report an incident', html)
        self.assertIn('Track a report', html)
        self.assertIn('nav-back-welcome', html)
        self.assertIn('data-view="welcome"', html)
        self.assertIn('data-view="overview"', html)
        self.assertIn('data-view="report"', html)
        self.assertIn('data-view="track"', html)
        self.assertIn('data-view="admin"', html)

    def test_app_js_safety(self):
        js = (Path(app.ROOT) / 'web/app.js').read_text(encoding='utf-8')
        self.assertNotIn('innerHTML', js)
        self.assertIn("'welcome'", js)
        self.assertIn("show('welcome')", js)

    def test_style_css_responsiveness(self):
        css = (Path(app.ROOT) / 'web/style.css').read_text(encoding='utf-8')
        self.assertIn('.welcome-cards', css)
        self.assertIn('@media(max-width:900px)', css)
        self.assertIn('@media(max-width:650px)', css)

    # 2. Guest flow verification
    def test_guest_can_report_and_track_without_account(self):
        report_data = {
            'title': 'Suspicious campus credential phishing',
            'category': 'Phishing',
            'severity': 'High',
            'description': 'Received suspicious email asking to reset student password via external domain.',
            'indicator': 'hxxp://phish-student.invalid'
        }
        status, res, _ = self.req('/api/reports', report_data)
        self.assertEqual(status, 201)
        self.assertIn('id', res)
        self.assertIn('tracking_key', res)
        ref_id = res['id']
        key = res['tracking_key']

        status, track_res, _ = self.req('/api/track', {'id': ref_id, 'tracking_key': key})
        self.assertEqual(status, 200)
        self.assertEqual(track_res['id'], ref_id)
        self.assertEqual(track_res['status'], 'Submitted')
        self.assertNotIn('description', track_res)
        self.assertNotIn('tracking_hash', track_res)

    def test_guest_forbidden_from_privileged_endpoints(self):
        status, res, _ = self.req('/api/reports')
        self.assertEqual(status, 401)

        report_data = {
            'title': 'Suspicious malware download link',
            'category': 'Malware',
            'severity': 'Critical',
            'description': 'Malicious executable masquerading as homework assignment attachment.',
            'indicator': 'hxxp://malware.invalid/payload.exe'
        }
        _, rep, _ = self.req('/api/reports', report_data)
        ref_id = rep['id']

        status, _, _ = self.req(f'/api/reports/{ref_id}/status', {'status': 'Resolved'})
        self.assertEqual(status, 401)

    # 3. Admin login and triage flow
    def test_admin_login_invalid_password(self):
        status, res, _ = self.req('/api/login', {'password': 'wrong-password'})
        self.assertEqual(status, 401)
        self.assertEqual(res.get('error'), 'Incorrect administrator password.')

    def test_admin_login_review_status_update_and_logout(self):
        report_data = {
            'title': 'Unauthorized network scan detected',
            'category': 'Other',
            'severity': 'Medium',
            'description': 'Multiple repeated connection attempts to internal port 8000 within 1 minute.',
            'indicator': '192.168.1.100'
        }
        _, rep, _ = self.req('/api/reports', report_data)
        ref_id = rep['id']

        status, login_res, hdr = self.req('/api/login', {'password': app.ADMIN_PASSWORD})
        self.assertEqual(status, 200)
        self.assertIn('csrf', login_res)
        cookie = hdr['Set-Cookie'].split(';')[0]
        auth_hdr = {'Cookie': cookie, 'X-CSRF-Token': login_res['csrf']}

        status, reports_res, _ = self.req('/api/reports', headers=auth_hdr)
        self.assertEqual(status, 200)
        self.assertEqual(len(reports_res['reports']), 1)
        self.assertEqual(reports_res['reports'][0]['id'], ref_id)
        self.assertEqual(reports_res['reports'][0]['status'], 'Submitted')

        status, update_res, _ = self.req(f'/api/reports/{ref_id}/status', {'status': 'Under review'}, headers=auth_hdr)
        self.assertEqual(status, 200)
        self.assertEqual(update_res['status'], 'Under review')

        status, track_res, _ = self.req('/api/track', {'id': ref_id, 'tracking_key': rep['tracking_key']})
        self.assertEqual(status, 200)
        self.assertEqual(track_res['status'], 'Under review')

        status, logout_res, _ = self.req('/api/logout', {}, headers=auth_hdr)
        self.assertEqual(status, 200)

        status, _, _ = self.req('/api/reports', headers=auth_hdr)
        self.assertEqual(status, 401)


if __name__ == '__main__':
    unittest.main()
