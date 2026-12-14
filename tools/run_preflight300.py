"""Opt-in wrapper around the existing Patch298 neutral runner. No new runner/ROM."""
from pathlib import Path
import json,sys,subprocess,hashlib
from preflight300 import preflight

def run(lab,case,out,save,receipt):
    lab,case,out,save,receipt=map(Path,(lab,case,out,save,receipt))
    if out.exists() or receipt.exists():raise ValueError('fresh output and receipt required')
    if hashlib.sha256((lab/'scenario.py').read_bytes()).hexdigest()!='a8208c406badb127c8ea1d59858e762f2e8287a9284cb833ec793dd284348795':
        raise ValueError('unrecognized observer runner')
    config=json.loads(case.read_text());r=preflight((lab/'lab.gba').read_bytes(),config)
    receipt.write_text(json.dumps(r,indent=2)+'\n')
    if not r['static_pass']:return 2
    return subprocess.run([sys.executable,str(lab/'scenario.py'),str(case),str(out),'--save',str(save),'--frames','6000']).returncode

if __name__=='__main__':sys.exit(run(*sys.argv[1:]))
