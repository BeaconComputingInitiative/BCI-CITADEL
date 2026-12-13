# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: 107ab0603c027ef8a735e5fe893a7c63de53875238912d134c83d021c175d5c0
# BEACON COMPUTING INITIATIVE | Developer Seal: CJB-DEV-2026-12
# BCI-CITADEL-C01 | Integrity: SHA256SUMS
"""Local prototype store. No tenant identity, production authority or host filesystem access."""
import sqlite3, hashlib, json, time, uuid, base64, binascii
from pathlib import Path
from .adapters import Adapters
from .isolation import Sandboxed
from .integrations import registry_snapshot, host_summary
from .storage import plan, require_space, require_protected, identity
from .terminal import dispatch, COMMANDS

VERSION = '0.3.2-alpha.1'
SEAL = 'CJB-DEV-2026-12'
MAX_FILE = 4 * 1024 * 1024
GATES = ('identity', 'device_trust', 'authority', 'policy', 'evidence', 'qualification')
MODULES = [
    ('vault','BCI Vault','Information','LOCAL PREVIEW','Isolated document store; no host or cloud sync.'),
    ('messages','BCIMessages','Communication','LOCAL PREVIEW','Local notes and Vault evidence links; optional native application launch; no remote delivery or E2EE claim.'),
    ('terminal','BCITerminal','Service console','LOCAL PREVIEW','CITADEL Core commands only. No host shell or native process launch. Original terminal frontend integration pending.'),
    ('governance','BCI Governance','Authority','LOCAL PREVIEW','Local workability proposals plus read-only approved historical registry verification; no binding approvals.'),
    ('chronos','Chronos','Intelligence','HOLD','Native ORBIT11 engine not qualified; no substitute model.'),
    ('secops','BCI SEC-OPS','Security','HOLD','Explicit local binding; fixed original Nexus host-summary action, no model or privileged operation.'),
    ('aperture','BCI APERTURE','Web and research','HOLD','Dedicated installed Chromium-family browser preview; proprietary fork and encryption not bundled.'),
    ('crypto','CITADEL Crypto','Encryption','HOLD','Optional gocryptfs workspace; runtime and recovery qualification pending.'),
    ('storage','CITADEL Storage','Provisioning','HOLD','Adaptive filesystem reserve and browser cache targets; not a hard quota.'),
    ('lock','BCILock','Trust','PLACEHOLDER','Explicitly deferred. No device trust or enforcement.'),
    ('orbit','ORBIT11','Foundation','HOLD','Unified Modular Intelligence; native runtime unbound.'),
]

def permitted(conditions):
    """Permitted iff every required predicate is literally True; unknown fails closed."""
    return set(conditions) == set(GATES) and all(conditions[k] is True for k in GATES)

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')

def digest(data): return hashlib.sha256(data).hexdigest()
def now(): return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
def uid(): return uuid.uuid4().hex

def clean(value, limit, label):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or '\x00' in value:
        raise ValueError(f'Invalid {label} (1–{limit} characters).')
    return value.strip()

def filename(value):
    value = clean(value, 160, 'name')
    if value in ('.','..') or any(c in value for c in '/\\') or any(ord(c)<32 or ord(c)==127 for c in value):
        raise ValueError('Use a single file or folder name.')
    return value

class Store:
    def __init__(self, root, protected=False):
        root = Path(root); self.root=root; self.protected=protected
        if protected: require_protected(root)
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.adapters=Adapters(root); self.sandboxed=Sandboxed(root)
        self.installation_id=identity(root)
        self.db = sqlite3.connect(root/'citadel.sqlite3', check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript('''
        PRAGMA foreign_keys=ON;
        CREATE TABLE IF NOT EXISTS files(id TEXT PRIMARY KEY, parent TEXT NOT NULL, name TEXT NOT NULL,
          kind TEXT NOT NULL CHECK(kind IN ('file','folder')), content BLOB, sha256 TEXT, created TEXT NOT NULL,
          deleted INTEGER NOT NULL DEFAULT 0);
        CREATE UNIQUE INDEX IF NOT EXISTS active_names ON files(parent,name) WHERE deleted=0;
        CREATE TABLE IF NOT EXISTS notes(id TEXT PRIMARY KEY, body TEXT NOT NULL, created TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS proposals(id TEXT PRIMARY KEY, title TEXT NOT NULL, workability TEXT NOT NULL,
          status TEXT NOT NULL, created TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS links(id TEXT PRIMARY KEY, file_id TEXT NOT NULL REFERENCES files(id),
          target_kind TEXT NOT NULL, target_id TEXT NOT NULL, sha256 TEXT NOT NULL, created TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS audit(seq INTEGER PRIMARY KEY, ts TEXT NOT NULL, action TEXT NOT NULL,
          detail TEXT NOT NULL, prev TEXT NOT NULL, hash TEXT NOT NULL);
        ''')
        self.db.commit()
    def close(self): self.db.close()
    def rows(self, sql, args=()): return [dict(x) for x in self.db.execute(sql,args)]
    def event(self, action, detail):
        last = self.db.execute('SELECT seq,hash FROM audit ORDER BY seq DESC LIMIT 1').fetchone()
        seq, prev = (last['seq']+1,last['hash']) if last else (1,'0'*64)
        ts=now(); payload={'seq':seq,'ts':ts,'action':action,'detail':detail,'prev':prev}
        self.db.execute('INSERT INTO audit VALUES (?,?,?,?,?,?)',(seq,ts,action,canonical(detail).decode(),prev,digest(canonical(payload))))
    def verify(self):
        prev='0'*64; expected=1
        for row in self.rows('SELECT * FROM audit ORDER BY seq'):
            try: detail=json.loads(row['detail'])
            except (ValueError, TypeError): return False
            payload={k:row[k] for k in ('seq','ts','action','prev')}; payload['detail']=detail
            if row['seq']!=expected or row['prev']!=prev or row['hash']!=digest(canonical(payload)): return False
            prev=row['hash']; expected+=1
        return True
    def parent(self, parent):
        if parent=='root': return parent
        if not isinstance(parent,str) or not self.db.execute("SELECT 1 FROM files WHERE id=? AND kind='folder' AND deleted=0",(parent,)).fetchone():
            raise ValueError('Folder unavailable.')
        return parent
    def item(self, item_id, deleted=0):
        row=self.db.execute('SELECT * FROM files WHERE id=? AND deleted=?',(item_id,deleted)).fetchone()
        if not row: raise ValueError('Item unavailable.')
        return row
    def state(self):
        return {'version':VERSION,'storage_plan':plan(self.root),'protected_storage':self.protected,'installation_id':self.installation_id,'seal':SEAL,'developer':'Chance Joaquin Boone','release_manifest_sha256':digest((Path(__file__).resolve().parent.parent/'SHA256SUMS').read_bytes()),'modules':[dict(zip(('id','name','role','status','detail'),x)) for x in MODULES],
          'files':self.rows('SELECT id,parent,name,kind,sha256,created,deleted,coalesce(length(content),0) AS size FROM files ORDER BY kind DESC,name COLLATE NOCASE'),
          'notes':self.rows('SELECT * FROM notes ORDER BY rowid DESC LIMIT 100')[::-1],
          'proposals':self.rows('SELECT * FROM proposals ORDER BY rowid DESC'),
          'audit':self.rows('SELECT * FROM audit ORDER BY seq DESC LIMIT 50'), 'audit_ok':self.verify(),
          'native':self.adapters.status(),'sandbox_bindings':{k:v for k,v in self.sandboxed.read().items() if k!='terminal'},'terminal_commands':list(COMMANDS),'links':self.rows('SELECT * FROM links ORDER BY rowid DESC'),
          'gates':{k:None for k in GATES},'execution_allowed':False}
    def change(self, action, data):
        if self.protected: require_protected(self.root)
        if not isinstance(data,dict): raise ValueError('Object required.')
        if action!='file.download':
            require_space(self.root, 2*len(canonical(data)))
        if self.protected and action=='secops.inspect':
            raise PermissionError('HOLD: native runtime isolation unqualified in protected mode.')
        if action=='managed.execute': raise PermissionError('HOLD: device trust and production authorization unavailable.')
        if action=='file.download':
            row=self.item(data.get('id'))
            if row['kind']!='file': raise ValueError('Not a file.')
            if digest(row['content'])!=row['sha256']: raise ValueError('HOLD: file integrity mismatch.')
            return {'name':row['name'],'content':base64.b64encode(row['content']).decode(),'sha256':row['sha256']}
        if not self.verify(): raise PermissionError('HOLD: local audit chain failed verification.')
        if action=='terminal.command':
            result=dispatch(self,data)
            with self.db: self.event('terminal.command',{'command':data['command'],'result_sha256':digest(canonical(result)),'authority':'NONE'})
            return result
        if action in ('registry.inspect','secops.inspect'):
            if data: raise ValueError('No arguments accepted for read-only inspection.')
            result=registry_snapshot() if action=='registry.inspect' else host_summary(self.adapters)
            with self.db: self.event(action,{'source_sha256':result.get('sha256',result.get('response_sha256')),'authority':'NONE'})
            return result
        if action=='native.launch':
            if set(data)!= {'module'} or not isinstance(data['module'],str): raise ValueError('Only module ID accepted.')
            if data['module']=='terminal': raise PermissionError('HOLD: Terminal is service-only; native launch disabled.')
            # This opens a user-approved local application; never grants managed authority.
            with self.db: self.event('native.launch.request',{'module':data['module']})
            result=self.sandboxed.launch(data['module']) if self.protected else self.adapters.launch(data['module'])
            with self.db: self.event('native.launch.started',result)
            return result
        with self.db:
            if action=='file.link':
                row=self.item(data.get('id')); kind=data.get('target_kind'); target=data.get('target_id')
                if row['kind']!='file' or digest(row['content'])!=row['sha256']: raise ValueError('Verified file required.')
                table={'proposal':'proposals','note':'notes'}.get(kind)
                if not table or not self.db.execute(f'SELECT 1 FROM {table} WHERE id=?',(target,)).fetchone(): raise ValueError('Existing target required.')
                i=uid(); self.db.execute('INSERT INTO links VALUES (?,?,?,?,?,?)',(i,row['id'],kind,target,row['sha256'],now()))
                detail={'id':i,'file_id':row['id'],'target_kind':kind,'target_id':target,'sha256':row['sha256']}
            elif action in ('folder.create','file.upload'):
                p=self.parent(data.get('parent','root')); name=filename(data.get('name')); i=uid(); raw=None; sha=None
                kind='folder' if action=='folder.create' else 'file'
                if kind=='file':
                    try: raw=base64.b64decode(data.get('content',''),validate=True)
                    except (ValueError,TypeError,binascii.Error): raise ValueError('Invalid file encoding.')
                    if len(raw)>MAX_FILE: raise ValueError('4 MiB file limit.')
                    sha=digest(raw)
                self.db.execute('INSERT INTO files VALUES (?,?,?,?,?,?,?,0)',(i,p,name,kind,raw,sha,now()))
                detail={'id':i,'kind':kind,'sha256':sha}
            elif action=='file.rename':
                row=self.item(data.get('id')); name=filename(data.get('name'))
                self.db.execute('UPDATE files SET name=? WHERE id=?',(name,row['id'])); detail={'id':row['id']}
            elif action=='file.trash':
                row=self.item(data.get('id'))
                if self.db.execute('SELECT 1 FROM files WHERE parent=? LIMIT 1',(row['id'],)).fetchone():
                    raise ValueError('Only empty folders can be moved to trash (restore or move children first).')
                self.db.execute('UPDATE files SET deleted=1 WHERE id=?',(row['id'],)); detail={'id':row['id']}
            elif action=='file.restore':
                row=self.item(data.get('id'),1); self.parent(row['parent'])
                self.db.execute('UPDATE files SET deleted=0 WHERE id=?',(row['id'],)); detail={'id':row['id']}
            elif action=='message.note':
                body=clean(data.get('body'),4000,'note'); i=uid()
                self.db.execute('INSERT INTO notes VALUES (?,?,?)',(i,body,now())); detail={'id':i}
            elif action=='proposal.create':
                title=clean(data.get('title'),160,'title'); evidence=clean(data.get('workability'),8000,'workability evidence'); i=uid()
                self.db.execute('INSERT INTO proposals VALUES (?,?,?,?,?)',(i,title,evidence,'DRAFT',now())); detail={'id':i}
            elif action=='proposal.submit':
                i=data.get('id'); r=self.db.execute('SELECT * FROM proposals WHERE id=?',(i,)).fetchone()
                if not r or r['status']!='DRAFT' or not r['workability'].strip(): raise ValueError('A draft with workability evidence is required.')
                self.db.execute("UPDATE proposals SET status='REVIEW REQUESTED' WHERE id=?",(i,)); detail={'id':i,'authority':'NONE'}
            else: raise ValueError('Unknown action.')
            self.event(action,detail)
        return {'ok':True}
