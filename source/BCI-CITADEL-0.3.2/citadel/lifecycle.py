# BEACON COMPUTING INITIATIVE | Developer: Chance Joaquin Boone | Developer Seal: CJB-DEV-2026-12 | Embedded-SHA256: a488591d00625be1a803eefd3513563a5d50c9e631e82e9f861e6e275a1e972f
"""Supervise only processes created by the current session; do not kill unrelated apps."""
import os, signal, subprocess

def stop(child):
    if child is None or child.poll() is not None:return
    # Signal only the exact owned child; never use global process-name matching.
    try:
        child.terminate();child.wait(timeout=4)
    except subprocess.TimeoutExpired:
        child.kill();child.wait(timeout=4)
    except ProcessLookupError:pass

def serve(server,shell=None,guard=None):
    server.timeout=0.5
    # Serve iff the shell is alive (or explicit headless mode) and the storage guard passes.
    while shell is None or shell.poll() is None:
        if guard:guard()
        server.handle_request()
    if shell.returncode:raise OSError('HOLD: desktop browser exited with status '+str(shell.returncode))
