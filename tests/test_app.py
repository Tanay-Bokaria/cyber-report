import http.client
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest

spec=importlib.util.spec_from_file_location('app',Path(__file__).resolve().parents[1]/'app.py')
app=importlib.util.module_from_spec(spec);spec.loader.exec_module(app)

class PlatformTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();app.DB=cls.tmp.name+'/test.db'
        app.ADMIN_PASSWORD='unit-test-password-long-enough';app.PUBLIC_ORIGIN='http://localhost:8000'
        app.init_db();cls.server=app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()
        try:
            cls.tmp.cleanup()
        except Exception:
            pass

    def setUp(self):
        app.buckets.clear();app.sessions.clear()
        with app.connect() as con:
            con.execute('DELETE FROM reports');con.execute('DELETE FROM audit')

    def req(self,path,data=None,headers=None,method=None):
        h={'Origin':app.PUBLIC_ORIGIN,'Content-Type':'application/json'};h.update(headers or {})
        conn=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=5)
        conn.request(method or ('GET' if data is None else 'POST'),path,body=None if data is None else json.dumps(data),headers=h)
        r=conn.getresponse();raw=r.read();hdr=dict(r.getheaders());conn.close()
        return r.status, json.loads(raw) if 'application/json' in hdr.get('Content-Type','') else raw.decode(), hdr

    def report(self,**kwargs):
        data=dict(title='Suspicious fee email',description='An email requested payment through an unfamiliar website.',category='Phishing',severity='High',indicator='hxxps://example.invalid');data.update(kwargs)
        return self.req('/api/reports',data)

    def login(self):
        status,body,headers=self.req('/api/login',{'password':app.ADMIN_PASSWORD});self.assertEqual(status,200)
        return {'Cookie':headers['Set-Cookie'].split(';')[0],'X-CSRF-Token':body['csrf']}

    def test_health(self): self.assertEqual(self.req('/health')[0],200)
    def test_create_and_private_tracking(self):
        code,r,_=self.report();self.assertEqual(code,201)
        code,b,_=self.req('/api/track',{'id':r['id'],'tracking_key':r['tracking_key']})
        self.assertEqual(code,200);self.assertNotIn('description',b);self.assertNotIn('tracking_hash',b)
    def test_secret_stored_hashed(self):
        _,r,_=self.report()
        with app.connect() as con: row=con.execute('SELECT tracking_hash FROM reports').fetchone()
        self.assertEqual(row[0],app.digest(r['tracking_key']));self.assertNotEqual(row[0],r['tracking_key'])
    def test_wrong_tracking_key(self):
        _,r,_=self.report();self.assertEqual(self.req('/api/track',{'id':r['id'],'tracking_key':'wrong'})[0],404)
    def test_no_public_report_list(self): self.assertEqual(self.req('/api/reports')[0],401)
    def test_origin_rejected(self): self.assertEqual(self.req('/api/reports',{},headers={'Origin':'https://evil.invalid'})[0],403)
    def test_missing_origin_rejected(self): self.assertEqual(self.req('/api/reports',{},headers={'Origin':''})[0],403)
    def test_wrong_media_type(self): self.assertEqual(self.req('/api/reports',{},headers={'Content-Type':'text/plain'})[0],415)
    def test_short_title(self): self.assertEqual(self.report(title='abcd')[0],400)
    def test_long_title(self): self.assertEqual(self.report(title='a'*121)[0],400)
    def test_title_boundary(self): self.assertEqual(self.report(title='a'*120)[0],201)
    def test_short_description(self): self.assertEqual(self.report(description='x'*19)[0],400)
    def test_description_boundary(self): self.assertEqual(self.report(description='x'*4000)[0],201)
    def test_invalid_category(self): self.assertEqual(self.report(category='Invalid')[0],400)
    def test_invalid_severity(self): self.assertEqual(self.report(severity=['High'])[0],400)
    def test_oversized_body(self): self.assertEqual(self.report(description='x'*25000)[0],413)
    def test_object_required(self): self.assertEqual(self.req('/api/reports',[])[0],400)
    def test_wrong_password(self): self.assertEqual(self.req('/api/login',{'password':'bad'})[0],401)
    def test_login_cookie_flags(self):
        code,_,headers=self.req('/api/login',{'password':app.ADMIN_PASSWORD});self.assertEqual(code,200)
        self.assertIn('HttpOnly',headers['Set-Cookie']);self.assertIn('SameSite=Strict',headers['Set-Cookie'])
    def test_status_requires_auth(self):
        _,r,_=self.report();self.assertEqual(self.req('/api/reports/'+r['id']+'/status',{'status':'Resolved'})[0],401)
    def test_csrf_required(self):
        _,r,_=self.report();auth=self.login();auth.pop('X-CSRF-Token')
        self.assertEqual(self.req('/api/reports/'+r['id']+'/status',{'status':'Resolved'},auth)[0],403)
    def test_review_and_audit(self):
        _,r,_=self.report();auth=self.login();self.assertEqual(self.req('/api/reports/'+r['id']+'/status',{'status':'Under review'},auth)[0],200)
        with app.connect() as con: self.assertEqual(con.execute('SELECT count(*) FROM audit').fetchone()[0],1)
        self.assertEqual(self.req('/api/reports',headers=auth)[1]['reports'][0]['status'],'Under review')
    def test_invalid_status(self):
        _,r,_=self.report();self.assertEqual(self.req('/api/reports/'+r['id']+'/status',{'status':'Deleted'},self.login())[0],400)
    def test_logout_revokes_session(self):
        auth=self.login();self.req('/api/logout',{},auth);self.assertEqual(self.req('/api/reports',headers=auth)[0],401)
    def test_login_throttle(self):
        for _ in range(5):self.req('/api/login',{'password':'bad'})
        self.assertEqual(self.req('/api/login',{'password':'bad'})[0],429)
    def test_submission_throttle(self):
        for _ in range(10):self.report()
        self.assertEqual(self.report()[0],429)
    def test_sql_injection_is_data(self):
        self.report(title="'; DROP TABLE reports; --")
        with app.connect() as con:self.assertEqual(con.execute('SELECT count(*) FROM reports').fetchone()[0],1)
    def test_browser_safety_headers(self):
        _,_,h=self.req('/');self.assertIn("script-src 'self'",h['Content-Security-Policy']);self.assertEqual(h['X-Frame-Options'],'DENY')
    def test_traversal_denied(self):self.assertEqual(self.req('/../app.py')[0],404)
    def test_tracking_secret_not_admin_visible(self):
        self.report();r=self.req('/api/reports',headers=self.login())[1]['reports'][0]
        self.assertNotIn('tracking_hash',r);self.assertNotIn('tracking_key',r)
    def test_unknown_reference(self):self.assertEqual(self.req('/api/track',{'id':'TD-NOTFOUND','tracking_key':'x'})[0],404)
    def test_persistent_after_reopen(self):
        _,r,_=self.report();app.init_db()
        self.assertEqual(self.req('/api/track',{'id':r['id'],'tracking_key':r['tracking_key']})[0],200)
    def test_script_payload_stored_as_text(self):
        self.report(title='<script>alert(1)</script>')
        body=self.req('/api/reports',headers=self.login())[1]
        self.assertEqual(body['reports'][0]['title'],'<script>alert(1)</script>')
        source=(Path(app.ROOT)/'web/app.js').read_text(encoding='utf-8');self.assertNotIn('innerHTML',source)
    def test_malformed_json(self):
        c=http.client.HTTPConnection('127.0.0.1',self.server.server_port)
        c.request('POST','/api/reports',body='{',headers={'Origin':app.PUBLIC_ORIGIN,'Content-Type':'application/json'})
        r=c.getresponse();self.assertEqual(r.status,400);r.read();c.close()

if __name__=='__main__': unittest.main(verbosity=2)
