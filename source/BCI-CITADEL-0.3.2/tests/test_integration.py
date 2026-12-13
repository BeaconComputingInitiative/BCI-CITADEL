# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: b55df1049d4e6e9e15e5795bc4611bd27f03ccf3a3da42d9c73df0a8c999a65a
# BEACON COMPUTING INITIATIVE | Developer Seal: CJB-DEV-2026-12 | Integrity: SHA256SUMS
import tempfile, unittest, os
from pathlib import Path
from unittest.mock import patch
from citadel.core import Store
from citadel.adapters import Adapters

class Integration(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.root=Path(self.temp.name); self.s=Store(self.root)
    def tearDown(self): self.s.close(); self.temp.cleanup()
    def test_cross_module_evidence(self):
        self.s.change('file.upload',{'name':'evidence.txt','content':'YWJj'}); f=self.s.state()['files'][0]
        self.s.change('message.note',{'body':'Evidence available'}); n=self.s.state()['notes'][0]
        self.s.change('proposal.create',{'title':'Project','workability':'Verified prototype'}); p=self.s.state()['proposals'][0]
        for kind,target in [('note',n),('proposal',p)]:
            self.s.change('file.link',{'id':f['id'],'target_kind':kind,'target_id':target['id']})
        self.assertEqual(len(self.s.state()['links']),2)
        self.assertTrue(all(x['sha256']==f['sha256'] for x in self.s.state()['links']))
        self.assertTrue(self.s.verify())
        with self.assertRaises(ValueError): self.s.change('file.link',{'id':f['id'],'target_kind':'note','target_id':'missing'})
    def test_bind_and_launch_contract(self):
        exe=self.root/'native'; exe.write_text('#!/bin/sh\nexit 0\n'); exe.chmod(0o700)
        a=Adapters(self.root); a.bind('messages',exe)
        self.assertTrue(a.status()['messages']['launchable'])
        with patch('citadel.adapters.subprocess.Popen') as popen:
            popen.return_value.pid=42
            self.assertEqual(self.s.change('native.launch',{'module':'messages'})['pid'],42)
            self.assertEqual(popen.call_args.args[0],[str(exe)])
            self.assertNotIn('shell',popen.call_args.kwargs)
            with self.assertRaises(ValueError):self.s.change('native.launch',{'module':'messages','command':'anything'})
            exe.write_text('#!/bin/sh\nexit 1\n')
            with self.assertRaises(PermissionError): self.s.change('native.launch',{'module':'messages'})
            self.assertEqual(popen.call_count,1)
        self.assertTrue(self.s.verify())
    def test_deferred_intelligence_and_lock(self):
        for module in ('chronos','orbit','lock'):
            with self.assertRaises(PermissionError): self.s.adapters.bind(module,'/bin/true')
            with self.assertRaises(PermissionError): self.s.change('native.launch',{'module':module})
        with self.assertRaises(PermissionError):self.s.change('native.launch',{'module':'messages'})
    def test_real_subprocess_fixture(self):
        from subprocess import Popen
        import time
        marker=self.root/'marker'; exe=self.root/'fixture'; exe.write_text(f'#!/bin/sh\nprintf ok > "{marker}"\n'); exe.chmod(0o700)
        self.s.adapters.bind('messages',exe)
        # Wait on actual child inside test to avoid zombie process warning.
        children=[]
        def spawn(*args,**kwargs):
            p=Popen(*args,**kwargs); children.append(p); return p
        with patch('citadel.adapters.subprocess.Popen',side_effect=spawn): self.s.change('native.launch',{'module':'messages'})
        self.assertEqual(children[0].wait(timeout=5),0); self.assertEqual(marker.read_text(),'ok')
