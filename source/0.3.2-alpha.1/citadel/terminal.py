# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: bbd3595023abbb96a46e03e6170cdfac1cdac2d4aea720af2738b260b89f4fab
"""Service-only console. No shell parser, subprocess, arbitrary paths or network."""
from .storage import plan

COMMANDS=('help','status','storage','audit.verify','vault.status','messages.status','governance.status')

def dispatch(store,data):
    # Dispatch iff the entire input is one exact allowlisted identifier, without arguments.
    if set(data)!={'command'} or not isinstance(data['command'],str) or data['command'] not in COMMANDS:
        raise PermissionError('HOLD: unknown service command; type help. Host shell is disabled.')
    name=data['command']
    if name=='help': result={'commands':list(COMMANDS)}
    elif name=='status': result={'core':'ONLINE','protected_storage':store.protected,'managed_execution':False,'host_shell':False,'authority':'NONE'}
    elif name=='storage': result=plan(store.root)
    elif name=='audit.verify': result={'chain_valid':store.verify(),'scope':'local unsigned journal'}
    else:
        queries={'vault.status':'SELECT count(*) FROM files WHERE deleted=0','messages.status':'SELECT count(*) FROM notes','governance.status':'SELECT count(*) FROM proposals'}
        result={'local_records':store.db.execute(queries[name]).fetchone()[0]}
    return {'command':name,'result':result,'scope':'CITADEL LOCAL CORE','authority':'NONE'}
