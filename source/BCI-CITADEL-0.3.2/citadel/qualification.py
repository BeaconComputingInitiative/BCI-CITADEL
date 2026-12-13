# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: f9af542385ade956a9add9e17a3cff5ce3dca61826ec7b01d8394c418ff5fff3
# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12
"""Opt-in browser and namespace probes, never disable Chromium security."""
import argparse, json, os, shutil, subprocess, tempfile, threading
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from .storage import plan
from .crypto_probe import qualify as crypto_qualify
from .isolation import probe as isolation_probe
from .integrations import inventory

class Fixture(BaseHTTPRequestHandler):
    def do_GET(self):
        b=b'<!doctype html><title>CITADEL LOCAL PROBE</title><p>BCI-CITADEL-LOCAL-OK</p>'
        self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def log_message(self,*a):pass

def probe_browser(public=False):
    exe=next((p for n in ('chromium','chromium-browser','google-chrome','brave-browser') if (p:=shutil.which(n))),None)
    result={'browser':exe,'local':'HOLD','public_https':'NOT RUN','sandbox':'UNVERIFIED','reason':''}
    if not exe or os.geteuid()==0:result['reason']='Requires non-root Chromium installation';return result
    with tempfile.TemporaryDirectory(prefix='citadel-browser-') as d:
        def run(url,marker):
            argv=[exe,'--headless','--no-first-run','--no-default-browser-check','--user-data-dir='+str(Path(d)/'profile'),'--dump-dom',url]
            try:
                r=subprocess.run(argv,stdin=subprocess.DEVNULL,capture_output=True,timeout=25)
                return 'PASS' if r.returncode==0 and marker in r.stdout else 'HOLD'
            except (OSError,subprocess.TimeoutExpired):return 'HOLD'
        with HTTPServer(('127.0.0.1',0),Fixture) as s:
            t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
            try:result['local']=run('http://127.0.0.1:'+str(s.server_port),'BCI-CITADEL-LOCAL-OK'.encode())
            finally:s.shutdown();t.join()
        if public and result['local']=='PASS':result['public_https']=run('https://example.com/',b'Example Domain')
    return result

def sandbox_probe():
    exe=shutil.which('bwrap')
    if not exe or os.geteuid()==0:return {'status':'HOLD','reason':'bubblewrap unavailable or root; no sandbox qualification'}
    # Read-only base system, private /tmp and /proc, no home or network namespace sharing.
    args=[exe,'--unshare-all','--die-with-parent','--new-session','--ro-bind','/usr','/usr','--proc','/proc','--dev','/dev','--tmpfs','/tmp','--dir','/home']
    for p in ('/bin','/lib','/lib64'):
        if Path(p).exists():args+=['--ro-bind',p,p]
    args+=['--clearenv','--setenv','PATH','/usr/bin:/bin','/bin/sh','-c','test ! -e /home/$(id -un) && test ! -e /etc/passwd && echo BCI-SANDBOX-FIXTURE']
    try:
        r=subprocess.run(args,capture_output=True,timeout=8)
        return {'status':'PASS FIXTURE' if r.returncode==0 and b'BCI-SANDBOX-FIXTURE' in r.stdout else 'HOLD','scope':'namespace fixture only; native applications not qualified'}
    except (OSError,subprocess.TimeoutExpired):return {'status':'HOLD','scope':'namespace fixture only'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--public-web',action='store_true');p.add_argument('--crypto-test',action='store_true');p.add_argument('--report',type=Path,help='Create new private JSON evidence report (never overwrite)');a=p.parse_args()
    report={'developer':'Chance Joaquin Boone','seal':'CJB-DEV-2026-12','storage':plan(Path.home()),'browser':probe_browser(a.public_web),'namespace':isolation_probe(),'crypto':crypto_qualify(Path.home()) if a.crypto_test else {'status':'NOT RUN'},'integrations':inventory(),'production':'HOLD'}
    data=json.dumps(report,indent=2)+'\n'
    if a.report:
        fd=os.open(a.report,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,'w') as f:f.write(data)
        import hashlib
        print('Evidence SHA-256: '+hashlib.sha256(data.encode()).hexdigest())
    print(data,end='')
if __name__=='__main__':main()
