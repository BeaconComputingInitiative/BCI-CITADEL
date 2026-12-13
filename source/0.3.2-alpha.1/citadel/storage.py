# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: 8b0ad265ec444a860242174b6afff9c7c555b762a372cf0b2e49492e41eb41c2
# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12
"""Adaptive storage guard and optional gocryptfs-backed new workspace. No destructive disk operations."""
import argparse, json, os, re, shutil, subprocess, stat, uuid
from pathlib import Path
from .adapters import default_root
MIB=1024**2

def plan(root, usage=None):
    d=usage or shutil.disk_usage(root)
    reserve=max(64*MIB, (d.total*15+99)//100)
    budget=max(0,d.free-reserve)
    return {'total_bytes':d.total,'free_bytes':d.free,'reserve_bytes':reserve,'write_budget_bytes':budget,
            'browser_cache_bytes':min(512*MIB,max(0,budget//20)), 'policy':'15% filesystem reserve, minimum 64 MiB; adaptive, not a hard filesystem quota'}

def require_space(root, requested=0):
    p=plan(root)
    # Write iff projected growth plus transaction headroom fits available budget.
    if requested<0 or p['write_budget_bytes'] < requested+8*MIB:
        raise PermissionError('HOLD: storage reserve would be crossed; free disk space first.')
    return p

def private_dir(p):
    p=Path(p); p.mkdir(mode=0o700,parents=True,exist_ok=True); s=p.stat()
    if p.is_symlink() or not stat.S_ISDIR(s.st_mode) or s.st_uid!=os.getuid() or s.st_mode&0o077:
        raise PermissionError('HOLD: private user-owned directory required: '+str(p))
    return p

def paths():
    base=default_root().parent/'bci-citadel-protected'
    return base,base/'cipher',base/'workspace'

def mount_type(path, mountinfo=None):
    target=str(Path(path).absolute()); raw=mountinfo if mountinfo is not None else Path('/proc/self/mountinfo').read_text()
    for line in reversed(raw.splitlines()):
        left,sep,right=line.partition(' - ')
        if not sep: continue
        fields=left.split(); tail=right.split()
        if len(fields)<6 or not tail: continue
        mount=re.sub(r'\\([0-7]{3})',lambda m:chr(int(m.group(1),8)),fields[4])
        if mount==target:return tail[0]
    return None

def require_protected(root):
    _,cipher,expected=paths(); root=Path(root).absolute()
    if root!=expected.absolute() or mount_type(root)!='fuse.gocryptfs' or not (cipher/'gocryptfs.conf').is_file():
        raise PermissionError('HOLD: expected gocryptfs workspace not mounted. Run --storage unlock; no plaintext fallback.')
    private_dir(root)
    return root

def identity(root):
    p=Path(root)/'installation-id.json'
    if p.is_symlink():raise PermissionError('HOLD: installation ID must not be symlink.')
    if not p.exists():
        fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,'w') as f:json.dump({'installation_id':str(uuid.uuid4()),'developer':'Chance Joaquin Boone','seal':'CJB-DEV-2026-12'},f)
    if p.is_symlink() or not p.is_file() or p.stat().st_uid!=os.getuid() or p.stat().st_mode&0o077:raise PermissionError('HOLD: unsafe installation ID.')
    return json.loads(p.read_text())['installation_id']

def cli():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['status','init','unlock','setup','lock']);a=p.parse_args()
    os.umask(0o077);base,cipher,mount=paths()
    if a.action=='status':
        print(json.dumps({'workspace':str(mount),'mounted':mount_type(mount)=='fuse.gocryptfs','gocryptfs':bool(shutil.which('gocryptfs')),'storage':plan(base if base.exists() else Path.home())},indent=2));return
    if a.action=='lock':
        from .server import acquire_instance
        lockfd=acquire_instance(default_root().parent/'bci-citadel-session-lock')
        try:
            if mount_type(mount)!='fuse.gocryptfs':raise PermissionError('HOLD: protected mount not present.')
            unmount=shutil.which('fusermount3') or shutil.which('fusermount')
            if not unmount:raise PermissionError('HOLD: fusermount unavailable.')
            subprocess.run([unmount,'-u',str(mount)],check=True)
            if mount_type(mount):raise PermissionError('HOLD: still mounted.')
            print('[PASS] Workspace locked.')
        finally:os.close(lockfd)
        return
    if os.geteuid()==0 or not shutil.which('gocryptfs'):raise PermissionError('HOLD: install gocryptfs from your OS package manager; run as a normal user.')
    if not os.isatty(0):raise PermissionError('HOLD: interactive terminal required for passphrase; never pass it on the command line.')
    private_dir(base);private_dir(cipher)
    if a.action=='setup' and mount_type(mount)=='fuse.gocryptfs':
        require_protected(mount);print('[READY] Already unlocked.');return
    if a.action=='init' or (a.action=='setup' and not (cipher/'gocryptfs.conf').exists()):
        if any(cipher.iterdir()):raise PermissionError('HOLD: existing cipher directory; use unlock.')
        require_space(base)
        subprocess.run(['gocryptfs','-init',str(cipher)],check=True);print('Keep the recovery key offline.')
        if a.action=='init':return
    if not (cipher/'gocryptfs.conf').is_file():raise PermissionError('HOLD: initialize first.')
    if mount_type(mount):raise PermissionError('HOLD: mountpoint already occupied; inspect before proceeding.')
    private_dir(mount)
    if any(mount.iterdir()):raise PermissionError('HOLD: mountpoint is not empty; no automatic migration.')
    subprocess.run(['gocryptfs',str(cipher),str(mount)],check=True)
    require_protected(mount);print('[READY] Protected workspace mounted; launch with --protected. Close all applications, then run --storage lock.')
if __name__=='__main__':
    try:cli()
    except (OSError,ValueError,subprocess.CalledProcessError) as e:raise SystemExit('[HOLD] '+str(e))
