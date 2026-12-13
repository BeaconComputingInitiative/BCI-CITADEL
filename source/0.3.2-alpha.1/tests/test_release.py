# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: 3fdaa116e61ce06ade5f8854a1e3f5c19c5322dc2dffa86c0b42fc0a43360333
# BEACON COMPUTING INITIATIVE | Developer Seal: CJB-DEV-2026-12
import tempfile, unittest, os, hashlib, re, threading, urllib.request, json, base64
from pathlib import Path
from unittest.mock import patch
from citadel.server import acquire_instance,browser_command,make_server,aperture_command,open_aperture
from citadel.adapters import Adapters
class Release(unittest.TestCase):
    def test_single_instance(self):
        with tempfile.TemporaryDirectory() as d:
            fd=acquire_instance(d)
            try:
                with self.assertRaises(BlockingIOError): acquire_instance(d)
            finally: os.close(fd)
            fd=acquire_instance(d); os.close(fd)
    def test_browser_isolation_flags(self):
        with tempfile.TemporaryDirectory() as d, patch('citadel.server.shutil.which',return_value='/usr/bin/chromium'),patch('citadel.server.os.geteuid',return_value=1000):
            args=browser_command(Path(d),'http://127.0.0.1:12345/#token')
            self.assertIn('--user-data-dir='+d+'/shell-profile',args)
            self.assertFalse(any('no-sandbox' in arg or 'ignore-certificate-errors' in arg for arg in args))
    def test_aperture_separate_profile(self):
        with tempfile.TemporaryDirectory() as d, patch('citadel.server.shutil.which',return_value='/usr/bin/chromium'),patch('citadel.server.os.geteuid',return_value=1000):
            args=aperture_command(Path(d))
            self.assertIn('--user-data-dir='+d+'/aperture-profile',args)
            self.assertEqual(args[-1],'about:blank')
            self.assertFalse(any('no-sandbox' in arg or 'ignore-certificate-errors' in arg or '--app=' in arg for arg in args))
            self.assertIn('--start-fullscreen',browser_command(Path(d),'http://127.0.0.1:1234',True))
    def test_aperture_launch_contract(self):
        with tempfile.TemporaryDirectory() as d:
            server=make_server(d)
            try:
                with patch('citadel.server.aperture_command',return_value=['/usr/bin/chromium','about:blank']),patch('citadel.server.subprocess.Popen') as proc:
                    proc.return_value.poll.return_value=None
                    self.assertEqual(open_aperture(server)['status'],'LAUNCH REQUESTED')
                    with self.assertRaises(PermissionError):open_aperture(server)
                    self.assertEqual(proc.call_count,1)
                    self.assertTrue(server.store.verify())
            finally:server.server_close();server.store.close()
    def test_reject_insecure_directory(self):
        with tempfile.TemporaryDirectory() as d:
            os.chmod(d,0o755)
            with self.assertRaises(PermissionError): acquire_instance(d)
    def test_duplicate_native_launch(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); a=Adapters(root); exe=root/'fixture';exe.write_text('#!/bin/sh\nexit 0\n');exe.chmod(0o700);a.bind('messages',exe)
            with patch('citadel.adapters.subprocess.Popen') as p:
                p.return_value.poll.return_value=None;a.launch('messages')
                with self.assertRaises(PermissionError): a.launch('messages')
                self.assertEqual(p.call_count,1)
    def test_local_artwork_delivery(self):
        with tempfile.TemporaryDirectory() as d:
            server=make_server(d); thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                for name in ('obsidian-bridge.jpg','obsidian-emblem.jpg'):
                    with urllib.request.urlopen('http://'+server.host_header+'/'+name,timeout=3) as response:
                        self.assertEqual(response.headers.get_content_type(),'image/jpeg')
                        self.assertIn("img-src 'self'",response.headers['Content-Security-Policy'])
                        self.assertTrue(response.read().startswith(b'\xff\xd8'))
            finally:
                server.shutdown();thread.join();server.server_close();server.store.close()
    def test_dashboard_http_workflow(self):
        with tempfile.TemporaryDirectory() as d:
            server=make_server(d); thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            base='http://'+server.host_header
            headers={'Authorization':'Bearer '+server.token,'Origin':base,'Content-Type':'application/json'}
            def call(action=None,data=None):
                url=base+('/api/action' if action else '/api/state')
                body=json.dumps({'action':action,'data':data}).encode() if action else None
                with urllib.request.urlopen(urllib.request.Request(url,data=body,headers=headers),timeout=3) as r:return json.load(r)
            try:
                initial=call(); self.assertFalse(initial['execution_allowed'])
                for mid in ('aperture','crypto','storage'):
                    self.assertEqual(next(x['status'] for x in initial['modules'] if x['id']==mid),'HOLD')
                call('folder.create',{'name':'Research'}); folder=call()['files'][0]['id']
                call('file.upload',{'parent':folder,'name':'evidence.txt','content':'YWJj'})
                call('message.note',{'body':'Evidence available'})
                call('proposal.create',{'title':'Demo','workability':'Verified prototype'})
                st=call(); f=next(x for x in st['files'] if x['kind']=='file'); n=st['notes'][0]; p=st['proposals'][0]
                for kind,target in [('note',n),('proposal',p)]:call('file.link',{'id':f['id'],'target_kind':kind,'target_id':target['id']})
                call('proposal.submit',{'id':p['id']}); call('file.rename',{'id':f['id'],'name':'verified.txt'})
                self.assertEqual(base64.b64decode(call('file.download',{'id':f['id']})['content']),b'abc')
                call('file.trash',{'id':f['id']}); call('file.restore',{'id':f['id']})
                st=call(); self.assertEqual(len(st['links']),2);self.assertTrue(st['audit_ok']);self.assertEqual(st['proposals'][0]['status'],'REVIEW REQUESTED');self.assertFalse(st['execution_allowed'])
            finally:server.shutdown();thread.join();server.server_close();server.store.close()
    def test_embedded_hashes(self):
        root=Path(__file__).resolve().parent.parent
        for line in (root/'SHA256SUMS').read_text().splitlines():
            actual,rel=line.split('  ',1); raw=(root/rel).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(),actual,rel)
            pattern=rb'Embedded-SHA256: ([a-f0-9]{64})'
            matches=list(re.finditer(pattern,raw));self.assertEqual(len(matches),1,rel)
            m=matches[0]; canonical=raw[:m.start(1)]+b'0'*64+raw[m.end(1):]
            self.assertEqual(hashlib.sha256(canonical).hexdigest(),m.group(1).decode(),rel)
            self.assertIn(b'Chance Joaquin Boone',raw,rel)
