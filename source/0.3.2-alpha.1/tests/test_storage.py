# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: 2e9a88af2cbdf438a64b6025a9f17c670ed07860912f36952bf53042eb1ae0b5
# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12
import tempfile, unittest, shutil, os
from pathlib import Path
from unittest.mock import patch
from citadel.storage import plan, require_space, mount_type, require_protected, identity, MIB
from citadel.core import Store
class Storage(unittest.TestCase):
    def test_capacity(self):
        for total,free in [(64,40),(128,60),(1024,700)]:
            p=plan('.',shutil._ntuple_diskusage(total*1024*MIB,(total-free)*1024*MIB,free*1024*MIB))
            self.assertEqual(p['write_budget_bytes'],max(0,p['free_bytes']-p['reserve_bytes']))
            self.assertLessEqual(p['browser_cache_bytes'],512*MIB)
    def test_low_disk_write_gate(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d)
            try:
                with patch('citadel.storage.shutil.disk_usage',return_value=shutil._ntuple_diskusage(1000*MIB,950*MIB,50*MIB)):
                    with self.assertRaises(PermissionError):s.change('message.note',{'body':'not written'})
                self.assertEqual(s.state()['notes'],[])
            finally:s.close()
    def test_mount_exactness(self):
        row='30 20 0:42 / /tmp/work\\040space rw,nosuid - fuse.gocryptfs gocryptfs rw\n'
        self.assertEqual(mount_type('/tmp/work space',row),'fuse.gocryptfs');self.assertIsNone(mount_type('/tmp/work',row))
    def test_protected_no_plaintext(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(PermissionError): Store(d,protected=True)
            self.assertFalse((Path(d)/'citadel.sqlite3').exists())
    def test_unique_identity(self):
        with tempfile.TemporaryDirectory() as a,tempfile.TemporaryDirectory() as b:
            self.assertEqual(identity(a),identity(a));self.assertNotEqual(identity(a),identity(b))
    def test_protected_native_denial(self):
        with tempfile.TemporaryDirectory() as d,patch('citadel.core.require_protected'):
            s=Store(d,protected=True)
            try:
                for a in ('native.launch','secops.inspect'):
                    with self.assertRaises(PermissionError):s.change(a,{'module':'terminal'} if a=='native.launch' else {})
            finally:s.close()
