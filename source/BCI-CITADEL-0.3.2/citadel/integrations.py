# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: 645f31572e935cd57be5c29d41961c317fbcf3eab317ddd503e86e340b2384f3
"""First-party read-only interfaces; no organizational authority or AI fallback."""
import hashlib, json, os, stat, subprocess, selectors, time
from pathlib import Path
from .adapters import Adapters, default_root

REGISTRY_NAME = 'BCI-Project-Registry.json'
# Historical approved Phase II snapshot, not an assertion of present authority.
REGISTRY_PIN = 'f14b882cda1ea048fb176cc3c70300e6cc6efb6d7baabc005bbdfa46ebb76cbe'

def bounded_read(path, limit):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as f:
        st = os.fstat(f.fileno())
        if not stat.S_ISREG(st.st_mode) or st.st_uid != os.getuid() or st.st_size > limit:
            raise PermissionError('HOLD: expected a bounded user-owned regular file.')
        data = f.read(limit + 1)
        if len(data) > limit:
            raise ValueError('HOLD: file exceeds read limit.')
        return data

def registry_snapshot(home=None, pin=REGISTRY_PIN):
    """Read if and only if the historical pin and strict detached sidecar agree."""
    base = Path(home if home is not None else Path.home()) / 'BCI'
    path = base / REGISTRY_NAME
    raw = bounded_read(path, 64 * 1024 * 1024)
    side = bounded_read(base / (REGISTRY_NAME + '.sha256'), 4096).decode('ascii')
    rows = [line.split() for line in side.splitlines() if line.strip() and not line.startswith('#')]
    actual = hashlib.sha256(raw).hexdigest()
    if not (rows == [[pin, REGISTRY_NAME]] and actual == pin):
        raise PermissionError('HOLD: registry differs from approved historical pin or sidecar; requalification required.')
    obj = json.loads(raw)
    if not isinstance(obj, (dict, list)):
        raise ValueError('HOLD: unexpected registry document.')
    # Never copy registry contents or expose arbitrary record fields to the browser.
    result = {'status':'VERIFIED HISTORICAL SNAPSHOT', 'sha256':actual, 'bytes':len(raw),
              'authority':'NONE', 'source':REGISTRY_NAME, 'read_only':True}
    if isinstance(obj, dict):
        result['top_level_fields'] = len(obj)
        for k in ('registry_version','version'):
            v=obj.get(k)
            if type(v) is int and 0 <= v <= 10**9:
                result['reported_version']=v; break
    else: result['records']=len(obj)
    return result

def host_summary(adapters):
    """Use the original Nexus CLI's fixed action, not Ollama, scanning or arbitrary shell."""
    p = adapters.checked('secops')
    expected = adapters.read()['secops']['sha256']
    # Explicit local binding required. This is a trusted local program, not an OS sandbox.
    # No user arguments, no shell, no inherited input; bounded response and execution time.
    raw=bytearray(); deadline=time.monotonic()+8
    with subprocess.Popen([str(p),'action','host.summary'],stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,cwd=Path.home()) as child:
        try:
            with selectors.DefaultSelector() as sel:
                sel.register(child.stdout,selectors.EVENT_READ)
                while True:
                    remaining=deadline-time.monotonic()
                    if remaining<=0 or not sel.select(remaining): raise PermissionError('HOLD: SEC-OPS action timed out.')
                    block=os.read(child.stdout.fileno(), min(8192,65537-len(raw)))
                    if not block: break
                    raw.extend(block)
                    if len(raw)>65536: raise PermissionError('HOLD: SEC-OPS response exceeds limit.')
            if child.wait(timeout=max(0.01,deadline-time.monotonic())):
                raise PermissionError('HOLD: SEC-OPS read-only action unavailable.')
        except subprocess.TimeoutExpired as exc:
            child.kill(); child.wait()
            raise PermissionError('HOLD: SEC-OPS action timed out.') from exc
        except BaseException:
            if child.poll() is None: child.kill()
            child.wait()
            raise
    result=json.loads(raw)
    if not isinstance(result,dict) or result.get('id')!='host.summary' or not isinstance(result.get('data'),dict):
        raise ValueError('HOLD: SEC-OPS response contract mismatch.')
    data=result['data']
    # Only scalar host-resource evidence; no credentials, command lines or network addresses.
    filtered={}
    for k in ('disk_total_gib','disk_used_gib'):
        v=data.get(k)
        if type(v) not in (int,float) or not 0<=v<=10**12: raise ValueError('HOLD: invalid resource metric.')
        filtered[k]=v
    loads=data.get('load_average')
    if not isinstance(loads,list) or len(loads)!=3 or any(type(v) not in (int,float) or not 0<=v<=10**9 for v in loads):
        raise ValueError('HOLD: invalid load metrics.')
    filtered['load_average']=loads
    return {'status':'READ-ONLY OBSERVATION','id':'host.summary','data':filtered,
            'source_executable_sha256':expected,
            'response_sha256':hashlib.sha256(raw).hexdigest(),'authority':'NONE'}

def inventory(root=None):
    a=Adapters(root or default_root())
    try: registry=registry_snapshot()
    except (OSError,ValueError,TypeError,UnicodeError): registry={'status':'HOLD','reason':'Approved registry snapshot unavailable or changed.'}
    return {'developer':'Chance Joaquin Boone','seal':'CJB-DEV-2026-12','native':a.status(),
            'registry':registry,'authority':'NONE','runtime_execution':False,
            'limitations':['Native launch is not end-to-end integration.', 'No original Chronos/ORBIT11 production qualification.', 'BCILock deferred.', 'No sandbox or encryption claim.']}

if __name__=='__main__':
    print(json.dumps(inventory(),indent=2))
