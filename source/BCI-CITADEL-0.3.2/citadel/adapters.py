# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: b29a4616d39d3851ee687981cc5f0ce5d1c5ab846a3dfb57e6a18f6e8667102e
# BEACON COMPUTING INITIATIVE | Developer Seal: CJB-DEV-2026-12
# CITADEL-C02 | Integrity: SHA256SUMS
"""Workstation discovery and explicit user-local native application bindings.
No command from HTTP is interpreted as executable code. No managed execution.
"""
import argparse, hashlib, json, os, shutil, stat, subprocess
from pathlib import Path

LAUNCHABLE = {'messages','governance','secops'}
KNOWN = {
    'terminal': (('bci-terminal','bciterminal'), ('BCI/Projects/BCITerminal',)),
    'messages': (('bci-messages','bcimessages'), ('BCI/Projects/BCIMessages','BCI/Projects/BCI-Messages')),
    'governance': (('bci-governance',), ('BCI/Projects/ORBIT11-GOV',)),
    'chronos': (('chronos',), ('BCI/Projects/Chronos-Foundation','BCI/Projects/ORBIT11/Adapters/Chronos')),
    'orbit': (('orbit11',), ('BCI/Projects/ORBIT11/repository',)),
    'secops': (('bci-nexus','bci-secops'), ('BCI/BCI-SEC-OPS/BCI-SEC-OPS','BCI/BCI-Nexus')),
}

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

def default_root(): return Path(os.environ.get('XDG_DATA_HOME',Path.home()/'.local/share'))/'bci-citadel'

class Adapters:
    def __init__(self,root): self.root=Path(root); self.config=self.root/'native-bindings.json'; self.children=[]; self.active={}
    def read(self):
        if not self.config.exists(): return {}
        st=self.config.stat()
        if self.config.is_symlink() or st.st_uid!=os.getuid() or st.st_mode & 0o077: raise PermissionError('HOLD: unsafe local adapter configuration permissions.')
        value=json.loads(self.config.read_text())
        if not isinstance(value,dict): raise ValueError('Invalid native bindings.')
        return value
    def bind(self,module,exe):
        if module not in LAUNCHABLE: raise PermissionError('HOLD: module cannot launch until native qualification or developer approval.')
        p=Path(exe).expanduser().resolve(strict=True)
        if not p.is_file() or not os.access(p,os.X_OK) or p.stat().st_mode & (stat.S_ISUID|stat.S_ISGID): raise ValueError('Select a regular executable without set-ID bits.')
        data=self.read(); data[module]={'path':str(p),'sha256':sha(p)}
        self.root.mkdir(mode=0o700,parents=True,exist_ok=True)
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w',dir=self.root,delete=False) as f:
            json.dump(data,f,indent=2); tmp=Path(f.name)
        os.replace(tmp,self.config)
        return data[module]
    def checked(self,module):
        if module not in LAUNCHABLE: raise PermissionError('HOLD: native launch disabled for this module.')
        row=self.read().get(module)
        if not isinstance(row,dict): raise PermissionError('HOLD: no explicit workstation binding.')
        p=Path(row['path'])
        # Launch iff exact local binding exists, is a regular executable, and its bytes match.
        if not (p.is_absolute() and p.is_file() and p.resolve()==p and os.access(p,os.X_OK) and not p.stat().st_mode & (stat.S_ISUID|stat.S_ISGID) and sha(p)==row['sha256']): raise PermissionError('HOLD: bound executable changed or is unavailable.')
        return p
    def status(self):
        out={}
        for name,(commands,paths) in KNOWN.items():
            candidates=[p for n in commands if (p:=shutil.which(n))]
            sources=[str(Path.home()/p) for p in paths if (Path.home()/p).is_dir()]
            status='SERVICE ONLY' if name=='terminal' else ('UNBOUND' if name in LAUNCHABLE else 'QUALIFICATION HOLD')
            bound=None
            if name in LAUNCHABLE:
                try: bound=str(self.checked(name)); status='BOUND / LOCAL LAUNCH'
                except (OSError,ValueError,KeyError,TypeError): pass
            out[name]={'status':status,'executable':bound,'candidates':candidates,'source_dirs':sources,'launchable':bound is not None}
        out['lock']={'status':'PLACEHOLDER','launchable':False,'candidates':[],'source_dirs':[]}
        return out
    def launch(self,module):
        p=self.checked(module)
        self.children=[child for child in self.children if child.poll() is None]
        previous=self.active.get(module)
        if previous is not None and previous.poll() is None: raise PermissionError('HOLD: application already running from this CITADEL session.')
        # No shell, arbitrary arguments, elevation, environment injection or browser-supplied paths.
        proc=subprocess.Popen([str(p)],cwd=Path.home(),stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
        self.children.append(proc); self.active[module]=proc
        return {'pid':proc.pid,'module':module,'status':'LAUNCH REQUESTED'}

def main():
    parser=argparse.ArgumentParser(description='BCI CITADEL native adapter configuration (local user only)')
    parser.add_argument('--data-dir',type=Path,default=default_root()); sub=parser.add_subparsers(dest='cmd',required=True)
    sub.add_parser('doctor'); b=sub.add_parser('bind'); b.add_argument('module',choices=sorted(LAUNCHABLE)); b.add_argument('executable')
    args=parser.parse_args(); os.umask(0o077); a=Adapters(args.data_dir)
    print('BEACON COMPUTING INITIATIVE | CJB-DEV-2026-12 | CITADEL-C02')
    print(json.dumps(a.status() if args.cmd=='doctor' else a.bind(args.module,args.executable),indent=2))
if __name__=='__main__': main()
