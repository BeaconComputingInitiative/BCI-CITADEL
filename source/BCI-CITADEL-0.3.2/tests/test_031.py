# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: 253de0dd4a1f1dccd21e0cdd6e614a5bc31263a6b50f678395253fc3b32d6994
import hashlib, tempfile, unittest, os
from pathlib import Path
from unittest.mock import patch, Mock
from citadel.isolation import verify_bundle, Sandboxed, command
from citadel.lifecycle import serve, stop
from citadel.crypto_probe import qualify

class Isolation(unittest.TestCase):
    def bundle(self,root):
        p=root/'app';p.mkdir();entry=p/'run';entry.write_text('#!/bin/sh\nexit 0\n');entry.chmod(0o700);(p/'SHA256SUMS').write_text(hashlib.sha256(entry.read_bytes()).hexdigest()+'  run\n');return p
    def test_verified_bundle_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.bundle(Path(d));self.assertEqual(len(verify_bundle(p,'run')),64)
            (p/'run').write_text('changed')
            with self.assertRaises(PermissionError):verify_bundle(p,'run')
    def test_unlisted_and_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.bundle(Path(d));(p/'extra').write_text('extra')
            with self.assertRaises(PermissionError):verify_bundle(p,'run')
            (p/'extra').unlink();(p/'link').symlink_to(p/'run')
            with self.assertRaises(PermissionError):verify_bundle(p,'run')
    def test_reject_traversal(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(PermissionError):verify_bundle(self.bundle(Path(d)),'../outside')
    def test_no_unsandboxed_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);ws=root/'ws';ws.mkdir(mode=0o700);a=Sandboxed(ws);p=self.bundle(root)
            a.bind('messages',p,'run')
            with patch('citadel.isolation.probe',return_value={'status':'HOLD'}),patch('citadel.isolation.subprocess.Popen') as spawn:
                with self.assertRaises(PermissionError):a.launch('messages')
                spawn.assert_not_called()
    def test_deferred_module(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);ws=root/'ws';ws.mkdir(mode=0o700);a=Sandboxed(ws)
            for module in ('lock','chronos','orbit'):
                with self.assertRaises(PermissionError):a.bind(module,self.bundle(root) if not (root/'app').exists() else root/'app','run')
    def test_namespace_command(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=self.bundle(root)
            with patch('citadel.isolation.sandbox_base',return_value=['bwrap','--unshare-all','--clearenv']):
                args=command(p,'run',root/'state');self.assertIn('--unshare-all',args);self.assertIn('--ro-bind',args);self.assertIn('--bind',args);self.assertNotIn('--share-net',args);self.assertNotIn(str(Path.home()),args);self.assertEqual(args[-1],'/app/run')
    def test_lifecycle_clean_exit(self):
        s=Mock();child=Mock();child.poll.side_effect=[None,0];child.returncode=0;guard=Mock();serve(s,child,guard);s.handle_request.assert_called_once();guard.assert_called_once()
    def test_lifecycle_failure(self):
        s=Mock();child=Mock();child.poll.return_value=9;child.returncode=9
        with self.assertRaises(OSError):serve(s,child)
        s.handle_request.assert_not_called()
    def test_crypto_absent_no_fake_pass(self):
        with patch('citadel.crypto_probe.shutil.which',return_value=None):self.assertEqual(qualify()['status'],'HOLD')
