from pathlib import Path
import hashlib
import json
import os
import subprocess
import threading
import time

HERE = Path(__file__).resolve().parent
STANDARDS = {
    'DDR5': ('DDR5_16Gb_x8', 'DDR5_4800B', 'GenericDDR'),
    'HBM3': ('HBM3_16Gb_8hi', 'HBM3_6400Mbps', 'HBM34'),
    'HBM4': ('HBM4_32Gb_8Hi', 'HBM4_8000Mbps', 'HBM34'),
}
MODES = ['baseline', 'hand', 'forward', 'dominance', 'combined']
CASES = [('read',128), ('mixed',512), ('mixed',32), ('h264',128)]

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p, data): Path(p).write_text(json.dumps(data, indent=2)+'\n')

def checked_process(args, log_path, *, env=None, cwd=None, timeout=300):
    """Blocking waitpid, independent watchdog; no timeout-polling timer."""
    expired = threading.Event()
    with Path(log_path).open('w') as log:
        started = time.perf_counter()
        child = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT,
                                 env=env, cwd=cwd)
        def expire():
            if child.poll() is None:
                expired.set()
                child.kill()
        watchdog = threading.Timer(timeout, expire)
        watchdog.daemon = True
        watchdog.start()
        try:
            code = child.wait()  # Deliberately no timeout argument.
            elapsed = time.perf_counter() - started
        finally:
            watchdog.cancel()
            watchdog.join()
        if expired.is_set(): raise subprocess.TimeoutExpired(args, timeout)
        if code: raise subprocess.CalledProcessError(code, args)
    return elapsed

def check_inputs(bundle):
    expected = json.loads((HERE/'expected-inputs.json').read_text())
    for name,digest in expected.items():
        if sha(bundle/name) != digest:
            raise RuntimeError('Input differs from the frozen bundle: '+name)
    return expected
