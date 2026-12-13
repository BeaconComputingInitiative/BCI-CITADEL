# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: 7b47e2e811d96a1f1b621d15711c172682c8b81b2a003dd3164256445b1c976e
# BEACON COMPUTING INITIATIVE | Developer Seal: CJB-DEV-2026-12
# BCI-CITADEL-C01 | Integrity: SHA256SUMS
import argparse, json, os, secrets, hmac, sqlite3, shutil, subprocess, fcntl, stat, sys
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from .core import Store
from .storage import require_space, require_protected, paths, private_dir
from .adapters import default_root
from .lifecycle import serve, stop

WEB=Path(__file__).resolve().parent.parent/'web'
ASSETS={'/':'index.html','/app.js':'app.js','/style.css':'style.css','/beacon.svg':'beacon.svg','/obsidian-bridge.jpg':'obsidian-bridge.jpg','/obsidian-emblem.jpg':'obsidian-emblem.jpg'}
MIME={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.svg':'image/svg+xml','.jpg':'image/jpeg'}

class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup(); self.connection.settimeout(10)
    def log_message(self,*args): pass  # no sensitive request logs
    def send(self, code, body, mime='application/json; charset=utf-8'):
        self.send_response(code); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
        self.end_headers(); self.wfile.write(body)
    def reply(self,code,data): self.send(code,json.dumps(data,ensure_ascii=False).encode())
    def host_ok(self): return self.headers.get('Host')==self.server.host_header
    def auth(self):
        return self.host_ok() and hmac.compare_digest(self.headers.get('Authorization','').encode(),('Bearer '+self.server.token).encode())
    def do_GET(self):
        if not self.host_ok(): return self.reply(403,{'error':'Host rejected.'})
        if self.path=='/api/state':
            if self.server.store.protected:
                try: require_protected(self.server.data_root)
                except OSError as e: return self.reply(403,{'error':str(e)})
            if not self.auth(): return self.reply(401,{'error':'Local session required.'})
            return self.reply(200,self.server.store.state())
        if self.path not in ASSETS: return self.reply(404,{'error':'Not found.'})
        path=WEB/ASSETS[self.path]; self.send(200,path.read_bytes(),MIME[path.suffix])
    def do_POST(self):
        if not self.auth() or self.headers.get('Origin')!='http://'+self.server.host_header:
            return self.reply(403,{'error':'Local session or origin rejected.'})
        if self.path!='/api/action': return self.reply(404,{'error':'Not found.'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=6*1024*1024 or self.headers.get_content_type()!='application/json': raise ValueError('Invalid request size/type.')
            payload=json.loads(self.rfile.read(n))
            if payload['action']=='aperture.launch':
                if payload.get('data',{})!={}: raise ValueError('No browser arguments accepted.')
                if not self.server.store.verify(): raise PermissionError('HOLD: audit chain invalid.')
                if self.server.store.protected: require_protected(self.server.data_root)
                result=open_aperture(self.server)
            else: result=self.server.store.change(payload['action'],payload.get('data',{}))
            self.reply(200,result)
        except (PermissionError, OSError) as e: self.reply(403,{'error':str(e)})
        except sqlite3.IntegrityError: self.reply(409,{'error':'Name already exists in this folder.'})
        except (ValueError,KeyError,TypeError,AttributeError) as e: self.reply(400,{'error':str(e)})

def make_server(root,port=0,protected=False):
    server=HTTPServer(('127.0.0.1',port),Handler); server.host_header=f'127.0.0.1:{server.server_port}'
    server.token=secrets.token_urlsafe(32); server.store=Store(root,protected); server.data_root=Path(root); server.aperture=None; return server

def acquire_instance(root):
    root=Path(root).absolute(); root.mkdir(mode=0o700,parents=True,exist_ok=True)
    st=root.stat()
    if root.is_symlink() or st.st_uid!=os.getuid() or st.st_mode & 0o077:
        raise PermissionError('HOLD: private user-owned data directory required.')
    for name in ('citadel.sqlite3','citadel.sqlite3-journal','citadel.sqlite3-wal','citadel.sqlite3-shm','native-bindings.json'):
        p=root/name
        if p.is_symlink() or (p.exists() and (not p.is_file() or p.stat().st_uid!=os.getuid() or p.stat().st_mode & 0o077)):
            raise PermissionError('HOLD: unsafe data file: '+name)
    fd=os.open(root/'instance.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        st=os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_uid!=os.getuid() or st.st_mode & 0o077: raise PermissionError('Unsafe instance lock.')
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        return fd
    except BaseException:
        os.close(fd); raise

def browser_command(root,url,fullscreen=False):
    browser=next((p for n in ('chromium','chromium-browser','google-chrome','brave-browser') if (p:=shutil.which(n))),None)
    if not browser or os.geteuid()==0: raise PermissionError('HOLD: installed Chromium-family browser and non-root session required.')
    cache=require_space(root)['browser_cache_bytes']; profile=root/'shell-profile'; profile.mkdir(mode=0o700,exist_ok=True)
    if profile.is_symlink() or profile.stat().st_uid!=os.getuid() or profile.stat().st_mode & 0o077: raise PermissionError('HOLD: unsafe shell profile.')
    # Separate shell profile; never disable Chromium sandbox or TLS validation.
    return [browser,'--user-data-dir='+str(profile),'--no-first-run','--no-default-browser-check','--disk-cache-size='+str(max(1,cache)),*(['--start-fullscreen'] if fullscreen else []),'--app='+url]

def aperture_command(root):
    # Browser opens iff supported executable and a private profile are available.
    browser=next((p for n in ('chromium','chromium-browser','google-chrome','brave-browser') if (p:=shutil.which(n))),None)
    if not browser or os.geteuid()==0: raise PermissionError('HOLD: installed Chromium-family browser and non-root session required.')
    cache=require_space(root)['browser_cache_bytes']; profile=Path(root)/'aperture-profile'; profile.mkdir(mode=0o700,exist_ok=True)
    if profile.is_symlink() or not profile.is_dir() or profile.stat().st_uid!=os.getuid() or profile.stat().st_mode & 0o077: raise PermissionError('HOLD: unsafe APERTURE profile.')
    return [browser,'--user-data-dir='+str(profile),'--no-first-run','--no-default-browser-check','--disk-cache-size='+str(max(1,cache)),'about:blank']

def open_aperture(server):
    if server.aperture is not None and server.aperture.poll() is None: raise PermissionError('APERTURE already launched; switch to its browser window.')
    argv=aperture_command(server.data_root)
    with server.store.db: server.store.event('aperture.launch.request',{'profile':'aperture-profile'})
    server.aperture=subprocess.Popen(argv,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
    return {'status':'LAUNCH REQUESTED','qualification':'HOLD'}

def main():
    p=argparse.ArgumentParser(description='BCI CITADEL — local-only alpha'); p.add_argument('--data-dir',type=Path,default=Path(os.environ.get('XDG_DATA_HOME',Path.home()/'.local/share'))/'bci-citadel'); p.add_argument('--no-browser',action='store_true'); p.add_argument('--app-window',action='store_true',help='Open a dedicated Chromium-family profile'); p.add_argument('--fullscreen',action='store_true',help='Start desktop full-screen; F11 exits full-screen'); p.add_argument('--protected',action='store_true',help='Require an unlocked gocryptfs workspace'); args=p.parse_args()
    os.umask(0o077); root=args.data_dir.absolute(); fd=None; global_fd=None; server=None; shell=None
    try:
        if os.geteuid()==0: raise PermissionError('HOLD: run CITADEL as a normal user.')
        if args.protected:
            if root!=default_root().absolute(): raise PermissionError('HOLD: custom data-dir prohibited in protected mode.')
            root=require_protected(paths()[2])
        global_fd=acquire_instance(default_root().parent/'bci-citadel-session-lock')
        fd=acquire_instance(root)
        require_space(root)
        server=make_server(root,protected=args.protected); url='http://'+server.host_header+'/#'+server.token
        print('BEACON COMPUTING INITIATIVE | Chance Joaquin Boone | CJB-DEV-2026-12 | CITADEL 0.3.2-alpha.1',flush=True)
        print('Alpha only. Ctrl+C stops the service. No confidential data; native isolation and recovery unqualified.',flush=True)
        if args.no_browser:
            print('Private session URL (do not share): '+url,flush=True)
        else:
            shell=subprocess.Popen(browser_command(root,url,args.fullscreen),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
        serve(server,shell,(lambda:require_protected(root)) if args.protected else None)
    except KeyboardInterrupt: pass
    except (OSError,ValueError) as e:
        print('[HOLD] '+str(e),file=sys.stderr); return 1
    finally:
        if server:
            stop(server.aperture)
            for child in list(server.store.sandboxed.active.values()):stop(child)
            for child in server.store.adapters.children:stop(child)
            server.server_close(); server.store.close()
        stop(shell)
        if fd is not None: os.close(fd)
        if global_fd is not None: os.close(global_fd)
    return 0
if __name__=='__main__': raise SystemExit(main())
