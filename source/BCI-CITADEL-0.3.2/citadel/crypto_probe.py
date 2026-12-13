# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: 2e6719f0a94fa593f0a1b053f723a2c1a83725249a18c6635cd62ac212097909
"""Disposable real gocryptfs qualification; never touches the actual user vault."""
import os, secrets, shutil, subprocess, tempfile
from pathlib import Path
from .storage import mount_type

def qualify(root=None):
    exe=shutil.which('gocryptfs'); unmount=shutil.which('fusermount3') or shutil.which('fusermount')
    if os.geteuid()==0 or not exe or not unmount or not Path('/dev/fuse').exists():
        return {'status':'HOLD','reason':'Normal user, gocryptfs, fusermount and /dev/fuse required.'}
    base=Path(tempfile.mkdtemp(prefix='citadel-crypto-check-',dir=root)); cipher=base/'cipher'; plain=base/'plain'; key=base/'key'; wrong=base/'wrong'; marker=secrets.token_hex(32).encode(); name='citadel-test-'+secrets.token_hex(10)
    cipher.mkdir(mode=0o700);plain.mkdir(mode=0o700)
    for p in (key,wrong):
        fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,'w') as f:f.write(secrets.token_hex(32)+'\n')
    def run(args):return subprocess.run(args,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=30)
    def lock():
        if mount_type(plain) and (run([unmount,'-u',str(plain)]).returncode!=0 or mount_type(plain)):raise OSError('Disposable mount could not be closed; no forced unmount.')
    result={'status':'HOLD'}
    try:
        if run([exe,'-init','-passfile',str(key),str(cipher)]).returncode:raise OSError('Initialization failed.')
        def unlock(p):return run([exe,'-passfile',str(p),str(cipher),str(plain)]).returncode
        if unlock(key) or mount_type(plain)!='fuse.gocryptfs':raise OSError('Mount failed.')
        with (plain/name).open('wb') as f:f.write(marker);f.flush();os.fsync(f.fileno())
        lock()
        if (plain/name).exists():raise OSError('Plaintext visible after unmount.')
        for p in cipher.rglob('*'):
            if name in p.name or (p.is_file() and marker in p.read_bytes()):raise OSError('Plaintext marker visible in ciphertext tree.')
        if unlock(wrong)==0 or mount_type(plain):raise OSError('Wrong key did not fail closed.')
        if unlock(key) or mount_type(plain)!='fuse.gocryptfs' or (plain/name).read_bytes()!=marker:raise OSError('Reopen or recovery failed.')
        lock();result={'status':'PASS','scope':'disposable init, write, unmount, ciphertext marker, wrong key rejection, remount and readback; not full-disk or backup qualification'}
    except (OSError,ValueError,subprocess.TimeoutExpired) as e:result={'status':'HOLD','reason':str(e)}
    finally:
        try:lock()
        except (OSError,subprocess.TimeoutExpired) as e:result={'status':'HOLD','reason':str(e),'manual_cleanup':str(base)}
        if not mount_type(plain):shutil.rmtree(base)
    return result
