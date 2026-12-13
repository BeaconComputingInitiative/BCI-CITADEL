# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: 7c1afe8cc814d718cc0be69b3e83ee43c2ca8185866840cccce5dbfc1829a6ef
import json, tempfile, unittest, threading, urllib.request, urllib.error
from pathlib import Path
from unittest.mock import patch
from citadel.core import Store
from citadel.server import make_server
from citadel.terminal import COMMANDS

class Terminal(unittest.TestCase):
    def test_service_commands_and_audit(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d)
            try:
                with patch('subprocess.Popen') as spawn:
                    for name in COMMANDS:
                        self.assertEqual(s.change('terminal.command',{'command':name})['command'],name)
                    spawn.assert_not_called()
                self.assertEqual(len(s.rows("SELECT * FROM audit WHERE action='terminal.command'")),len(COMMANDS))
                self.assertTrue(s.verify())
            finally:s.close()
    def test_no_shell_no_native_no_legacy_binding(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d)
            try:
                with patch('subprocess.Popen') as spawn:
                    for cmd in ('sh','status; id','help\nstatus','/bin/bash',' status','status --all',None, ['help']):
                        with self.assertRaises(PermissionError):s.change('terminal.command',{'command':cmd})
                    with self.assertRaises(PermissionError):s.change('terminal.command',{'command':'help','args':[]})
                    for f,args in ((s.adapters.bind,('terminal','/bin/true')),(s.adapters.launch,('terminal',)),(s.sandboxed.bind,('terminal',d,'run')),(s.sandboxed.launch,('terminal',)),(s.change,('native.launch',{'module':'terminal'}))):
                        with self.assertRaises(PermissionError):f(*args)
                    p=Path(d)/'native-bindings.json';p.write_text(json.dumps({'terminal':{'path':'/bin/true','sha256':'fake'}}));p.chmod(0o600)
                    self.assertFalse(s.adapters.status()['terminal']['launchable'])
                    with self.assertRaises(PermissionError):s.adapters.launch('terminal')
                    spawn.assert_not_called()
            finally:s.close()
    def test_audit_and_mount_gate(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d)
            try:
                s.change('terminal.command',{'command':'help'})
                s.db.execute("UPDATE audit SET hash='invalid'");s.db.commit()
                with self.assertRaises(PermissionError):s.change('terminal.command',{'command':'status'})
                s.protected=True
                with patch('citadel.core.require_protected',side_effect=PermissionError('unmounted')):
                    with self.assertRaises(PermissionError):s.change('terminal.command',{'command':'help'})
            finally:s.close()
    def test_http_service_authorization(self):
        with tempfile.TemporaryDirectory() as d:
            s=make_server(d); t=threading.Thread(target=s.serve_forever);t.start()
            try:
                origin='http://'+s.host_header
                def call(token,origin_header,command):
                    req=urllib.request.Request(origin+'/api/action',data=json.dumps({'action':'terminal.command','data':{'command':command}}).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+token,'Origin':origin_header})
                    with urllib.request.urlopen(req,timeout=3) as response:return json.load(response)
                self.assertEqual(call(s.token,origin,'status')['result']['host_shell'],False)
                for token,oh,cmd in [('bad',origin,'help'),(s.token,'http://example.com','help'),(s.token,origin,'bash')]:
                    with self.assertRaises(urllib.error.HTTPError) as e:call(token,oh,cmd)
                    self.assertEqual(e.exception.code,403)
            finally:s.shutdown();t.join();s.server_close();s.store.close()
