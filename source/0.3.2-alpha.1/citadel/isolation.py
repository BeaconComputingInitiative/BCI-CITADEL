# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: 306f1e88eba64b60aadeb12ee02ae852c3b3f85701dd9c37220215e6f5522206
"""Explicit local bundle binding. No host network, host home, X11, or DBus exposure."""
import argparse, hashlib, json, os, re, shutil, stat, subprocess, tempfile
from pathlib import Path
from .adapters import sha, LAUNCHABLE, default_root
from .storage import private_dir, require_protected, paths

ALLOWED={'messages','governance','secops'}

def verify_bundle(bundle, entry):
    bundle=Path(bundle).absolute(); entry=Path(entry)
    if not bundle.is_dir() or bundle.resolve()!=bundle or entry.is_absolute() or '..' in entry.parts:
        raise PermissionError('HOLD: regular bundle and relative entry required.')
    s=bundle.stat()
    if s.st_uid!=os.getuid() or s.st_mode&0o022:raise PermissionError('HOLD: unsafe bundle root.')
    manifest=bundle/'SHA256SUMS'
    if manifest.is_symlink() or not manifest.is_file(): raise PermissionError('HOLD: bundle manifest required.')
    raw=manifest.read_bytes()
    if len(raw)>2*1024*1024: raise ValueError('Manifest too large.')
    expected={}
    for line in raw.decode('utf-8').splitlines():
        if not line or line.startswith('#'):continue
        match=re.fullmatch(r'([0-9a-f]{64})  (.+)',line)
        if not match:raise ValueError('Invalid manifest row.')
        h,rel=match.groups(); p=Path(rel)
        if p.is_absolute() or '..' in p.parts or p==Path('SHA256SUMS') or p in expected:raise ValueError('Unsafe manifest path.')
        expected[p]=h
    actual=set()
    for p in bundle.rglob('*'):
        s=p.lstat()
        if s.st_uid!=os.getuid() or s.st_mode & (0o022|stat.S_ISUID|stat.S_ISGID) or p.is_symlink():raise PermissionError('HOLD: bundle must be user-owned, not group/other writable, and contain no symlinks or set-ID entries.')
        if stat.S_ISREG(s.st_mode): actual.add(p.relative_to(bundle))
        elif not stat.S_ISDIR(s.st_mode):raise PermissionError('HOLD: special file in bundle.')
    if actual!=set(expected)|{Path('SHA256SUMS')} or entry not in expected or not os.access(bundle/entry,os.X_OK):raise PermissionError('HOLD: incomplete bundle or nonexecutable entry.')
    for rel,h in expected.items():
        if sha(bundle/rel)!=h:raise PermissionError('HOLD: changed bundle member: '+str(rel))
    return hashlib.sha256(raw).hexdigest()

def sandbox_base():
    exe=shutil.which('bwrap')
    if not exe or os.geteuid()==0:raise PermissionError('HOLD: Bubblewrap and a normal user are required.')
    args=[exe,'--unshare-all','--die-with-parent','--new-session','--cap-drop','ALL','--ro-bind','/usr','/usr','--proc','/proc','--dev','/dev','--tmpfs','/tmp','--dir','/home','--dir','/etc','--dir','/run','--clearenv','--setenv','PATH','/usr/bin:/bin','--setenv','HOME','/home/citadel','--setenv','LANG','C.UTF-8']
    for p in ('/bin','/lib','/lib64','/etc/fonts','/etc/ld.so.cache'):
        if Path(p).exists():args+=['--ro-bind',p,p]
    return args

def command(bundle, entry, state, wayland=False):
    verify_bundle(bundle,entry)
    state=private_dir(state)
    args=sandbox_base()+['--ro-bind',str(bundle),'/app','--bind',str(state),'/home/citadel','--chdir','/app']
    if wayland:
        runtime=Path(os.environ.get('XDG_RUNTIME_DIR','/nonexistent')); name=os.environ.get('WAYLAND_DISPLAY','')
        if not re.fullmatch(r'[A-Za-z0-9_.-]+',name) or name in ('.','..'):raise PermissionError('HOLD: supported Wayland session required; no X11 fallback.')
        sock=runtime/name
        if not stat.S_ISSOCK(sock.lstat().st_mode) or sock.stat().st_uid!=os.getuid():raise PermissionError('HOLD: user-owned Wayland socket required.')
        args+=['--dir','/run/citadel','--ro-bind',str(sock),'/run/citadel/display','--setenv','XDG_RUNTIME_DIR','/run/citadel','--setenv','WAYLAND_DISPLAY','display','--setenv','QT_QPA_PLATFORM','wayland','--setenv','GDK_BACKEND','wayland']
    return args+['--','/app/'+str(entry)]

def probe():
    """Negative isolation checks use a disposable host sentinel and a private sandbox state."""
    try:
        with tempfile.TemporaryDirectory(prefix='citadel-isolation-') as d:
            base=Path(d); secret=base/'host-only'; secret.write_text('host-only'); state=private_dir(base/'state')
            args=sandbox_base()+['--bind',str(state),'/home/citadel','--','/usr/bin/python3','-I','-c',
                'import os,sys,socket; assert not os.path.exists(sys.argv[1]); assert not os.path.exists("/etc/passwd"); assert os.environ.get("DBUS_SESSION_BUS_ADDRESS") is None; assert len(socket.if_nameindex())==1 and socket.if_nameindex()[0][1]=="lo"; open("/home/citadel/proof","w").write("OK"); print("ISOLATED")',str(secret)]
            r=subprocess.run(args,stdin=subprocess.DEVNULL,capture_output=True,timeout=12)
            ok=r.returncode==0 and r.stdout.strip()==b'ISOLATED' and (state/'proof').read_text()=='OK' if (state/'proof').is_file() else False
            return {'status':'PASS' if ok else 'HOLD','scope':'disposable process: host sentinel, environment, network namespace and writable state','reason':'' if ok else r.stderr.decode(errors='replace')[:300]}
    except (OSError,ValueError,subprocess.TimeoutExpired) as e:return {'status':'HOLD','reason':str(e)[:300]}

class Sandboxed:
    def __init__(self,root):self.root=Path(root);self.config=self.root/'sandbox-bindings.json';self.active={}
    def read(self):
        if not self.config.exists():return {}
        s=self.config.lstat()
        if not stat.S_ISREG(s.st_mode) or s.st_uid!=os.getuid() or s.st_mode&0o077:raise PermissionError('HOLD: unsafe sandbox binding file.')
        return json.loads(self.config.read_text())
    def bind(self,module,bundle,entry):
        if module not in ALLOWED:raise PermissionError('HOLD: module deferred or requires proprietary runtime qualification.')
        bundle=Path(bundle).expanduser().absolute()
        if bundle==self.root or bundle in self.root.parents or self.root in bundle.parents:raise PermissionError('HOLD: application bundle must be separate from workspace.')
        pin=verify_bundle(bundle,entry); data=self.read();data[module]={'bundle':str(bundle),'entry':entry,'manifest_sha256':pin}
        with tempfile.NamedTemporaryFile(dir=self.root,mode='w',delete=False) as f:
            json.dump(data,f); tmp=f.name
        os.replace(tmp,self.config);return data[module]
    def launch(self,module):
        if module not in ALLOWED:raise PermissionError('HOLD: module not allowed.')
        if module in self.active and self.active[module].poll() is None:raise PermissionError('HOLD: sandbox application already running.')
        row=self.read().get(module)
        if not row:raise PermissionError('HOLD: no verified sandbox bundle binding.')
        bundle=Path(row['bundle']);entry=row['entry']
        if verify_bundle(bundle,entry)!=row['manifest_sha256']:raise PermissionError('HOLD: bundle manifest changed.')
        if probe()['status']!='PASS':raise PermissionError('HOLD: namespace qualification failed; no unsandboxed fallback.')
        state=private_dir(private_dir(self.root/'app-state')/module)
        args=command(bundle,entry,state,wayland=True)
        child=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
        self.active[module]=child
        return {'module':module,'pid':child.pid,'status':'SANDBOX LAUNCH REQUESTED','network':'DENIED','functional_qualification':'HOLD'}

def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest='action',required=True);s.add_parser('probe');s.add_parser('list');b=s.add_parser('bind');b.add_argument('module',choices=sorted(ALLOWED));b.add_argument('bundle');b.add_argument('entry');a=p.parse_args();os.umask(0o077)
    if a.action=='probe':result=probe()
    else:
        root=require_protected(paths()[2]); adapter=Sandboxed(root)
        result=adapter.read() if a.action=='list' else adapter.bind(a.module,a.bundle,a.entry)
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError) as e:raise SystemExit('[HOLD] '+str(e))
