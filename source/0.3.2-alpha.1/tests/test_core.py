# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: fc3dd395b17a3ca756c585feb88c1c1e899f03cb43e7e0b094e666ba0e00aa91
# BEACON COMPUTING INITIATIVE | Developer Seal: CJB-DEV-2026-12 | Integrity: SHA256SUMS
import base64, itertools, tempfile, unittest, threading, urllib.request, urllib.error, json
from citadel.core import Store, GATES, permitted, digest
from citadel.server import make_server
class Core(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory(); self.s=Store(self.tmp.name)
    def tearDown(self): self.s.close(); self.tmp.cleanup()
    def test_biconditional(self):
        for values in itertools.product((True,False,None),repeat=len(GATES)):
            self.assertEqual(permitted(dict(zip(GATES,values))),all(v is True for v in values))
        self.assertFalse(permitted(dict.fromkeys(GATES,1))); self.assertFalse(permitted({})); self.assertFalse(permitted({**dict.fromkeys(GATES,True),'extra':True}))
    def test_lock_and_execution_hold(self):
        st=self.s.state(); self.assertFalse(st['execution_allowed']); self.assertEqual(next(m['status'] for m in st['modules'] if m['id']=='lock'),'PLACEHOLDER')
        with self.assertRaises(PermissionError): self.s.change('managed.execute',dict.fromkeys(GATES,True))
    def test_file_cycle(self):
        self.s.change('folder.create',{'name':'Reports'}); folder=self.s.state()['files'][0]['id']; raw=b'BCI\x00\xff'
        self.s.change('file.upload',{'parent':folder,'name':'test.bin','content':base64.b64encode(raw).decode()}); f=next(x for x in self.s.state()['files'] if x['kind']=='file'); i=f['id']; self.assertEqual(f['sha256'],digest(raw))
        self.assertEqual(base64.b64decode(self.s.change('file.download',{'id':i})['content']),raw)
        self.s.change('file.rename',{'id':i,'name':'renamed.bin'}); self.s.change('file.trash',{'id':i}); self.s.change('file.restore',{'id':i}); self.assertTrue(self.s.verify())
        with self.assertRaises(ValueError): self.s.change('file.trash',{'id':folder})
    def test_invalid_names(self):
        for name in ('../bad','a/b','a\\b','..','\x00'):
            with self.assertRaises(ValueError): self.s.change('folder.create',{'name':name})
        self.assertEqual(self.s.state()['files'],[])
    def test_proposal(self):
        with self.assertRaises(ValueError): self.s.change('proposal.create',{'title':'Project','workability':' '})
        self.s.change('proposal.create',{'title':'Project','workability':'Prototype demonstrates workability.'}); p=self.s.state()['proposals'][0]
        self.s.change('proposal.submit',{'id':p['id']}); self.assertEqual(self.s.state()['proposals'][0]['status'],'REVIEW REQUESTED')
        with self.assertRaises(ValueError): self.s.change('proposal.submit',{'id':p['id']})
    def test_note_and_tampering(self):
        self.s.change('message.note',{'body':'Hello'}); self.assertTrue(self.s.verify()); self.s.db.execute("UPDATE audit SET action='forged'"); self.s.db.commit(); self.assertFalse(self.s.verify())
        with self.assertRaises(PermissionError): self.s.change('message.note',{'body':'Blocked'})
    def test_file_tampering(self):
        self.s.change('file.upload',{'name':'x','content':'YWJj'}); i=self.s.state()['files'][0]['id']; self.s.db.execute('UPDATE files SET content=? WHERE id=?',(b'forged',i)); self.s.db.commit()
        with self.assertRaises(ValueError): self.s.change('file.download',{'id':i})
class HTTP(unittest.TestCase):
    def test_local_session(self):
        with tempfile.TemporaryDirectory() as d:
            s=make_server(d); t=threading.Thread(target=s.serve_forever,daemon=True); t.start(); url='http://'+s.host_header; auth={'Authorization':'Bearer '+s.token}
            try:
                with self.assertRaises(urllib.error.HTTPError) as ctx: urllib.request.urlopen(url+'/api/state')
                self.assertEqual(ctx.exception.code,401)
                with urllib.request.urlopen(urllib.request.Request(url+'/api/state',headers=auth)) as r:self.assertFalse(json.load(r)['execution_allowed'])
                body=json.dumps({'action':'message.note','data':{'body':'test'}}).encode()
                for origin in ('http://evil.invalid',url):
                    req=urllib.request.Request(url+'/api/action',data=body,headers={**auth,'Origin':origin,'Content-Type':'application/json'})
                    if origin==url:
                        with urllib.request.urlopen(req) as r:self.assertEqual(r.status,200)
                    else:
                        with self.assertRaises(urllib.error.HTTPError) as ctx:urllib.request.urlopen(req)
                        self.assertEqual(ctx.exception.code,403)
            finally:s.shutdown();t.join();s.server_close();s.store.close()
if __name__=='__main__':unittest.main()
