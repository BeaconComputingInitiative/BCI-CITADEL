# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: dd9b10a788f74714e3ff8791f39984607f7e68e1495d27ac7349d40d4d5fc75e
import hashlib, json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from citadel.integrations import registry_snapshot, host_summary, REGISTRY_NAME
from citadel.core import Store

class OriginalBridges(unittest.TestCase):
    def test_registry_exact_pin_and_no_writes(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)/'BCI'; base.mkdir(); raw=b'{"registry_version":691,"private":"not exported"}'
            path=base/REGISTRY_NAME; path.write_bytes(raw); digest=hashlib.sha256(raw).hexdigest()
            side=base/(REGISTRY_NAME+'.sha256'); side.write_text(digest+'  '+REGISTRY_NAME+'\n')
            result=registry_snapshot(Path(d),digest)
            self.assertEqual(result['reported_version'],691); self.assertNotIn('private',str(result)); self.assertEqual(path.read_bytes(),raw)
            path.write_bytes(raw+b' ')
            with self.assertRaises(PermissionError): registry_snapshot(Path(d),digest)
    def test_registry_reject_symlink_and_sidecar(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)/'BCI'; base.mkdir(); src=base/'other'; src.write_bytes(b'{}'); (base/REGISTRY_NAME).symlink_to(src)
            with self.assertRaises(OSError): registry_snapshot(Path(d),'0'*64)
    def test_secops_fixed_action_and_audit(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); s=Store(root)
            try:
                exe=root/'nexus-fixture'; exe.write_text('#!/bin/sh\n[ "$#" = 2 ] && [ "$1" = action ] && [ "$2" = host.summary ] || exit 2\nprintf \'%s\\n\' \'{"id":"host.summary","data":{"disk_total_gib":100,"disk_used_gib":22,"load_average":[0.1,0.2,0.3],"hostname":"excluded"}}\'\n'); exe.chmod(0o700)
                s.adapters.bind('secops',exe)
                r=s.change('secops.inspect',{}); self.assertEqual(r['data']['disk_used_gib'],22); self.assertNotIn('hostname',str(r)); self.assertTrue(s.verify())
                with self.assertRaises(ValueError): s.change('secops.inspect',{'action':'network.scan'})
                exe.write_text('#!/bin/sh\nexit 0\n')
                with self.assertRaises(PermissionError): s.change('secops.inspect',{})
            finally: s.close()
    def test_registry_event_is_read_only(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d)
            try:
                with patch('citadel.core.registry_snapshot',return_value={'sha256':'a'*64,'authority':'NONE'}) as probe:
                    self.assertEqual(s.change('registry.inspect',{})['authority'],'NONE'); probe.assert_called_once_with()
                    self.assertEqual(s.state()['audit'][0]['action'],'registry.inspect'); self.assertFalse(s.state()['execution_allowed'])
            finally: s.close()
