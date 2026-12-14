"""Install the opt-in Patch298 observer into a fresh lab directory.
Exact accepted Patch297 runner, ROM, and auditor required; no changes to parent.
"""
from pathlib import Path
import hashlib, shutil, sys


def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def install(parent, out):
    parent=Path(parent).resolve();out=Path(out).resolve()
    assert not out.exists(), 'fresh output directory required'
    assert digest(parent/'scenario.py')=='1d5754c82c1a28be231dc495a416ec54d0fa245c07e7ed8edfc06cf5404d4b2c'
    assert digest(parent/'lab.gba')=='56f971c5598902008beedbadeee277a9bb1cc60da1138de00c4becd02b78f098'
    s=(parent/'scenario.py').read_text()
    edits=[
        ('P=pathlib.Path(__file__).resolve().parent','from prompt_hold298 import StablePrintHold, observe\nP=pathlib.Path(__file__).resolve().parent'),
        ("st=load_module('step_'+out.name,out/'step.py');commands=[];started=False;status='HOLD';state=None", "st=load_module('step_'+out.name,out/'step.py');commands=[];started=False;status='HOLD';state=None\n    hold=StablePrintHold();termination=None;observer=load_module('hold_audit_'+out.name,auditpath)"),
        ("status='VICTORY' if state['outcome']==1 else 'TERMINAL_OTHER';break\n        st.screen()", "status='VICTORY' if state['outcome']==1 else 'TERMINAL_OTHER';break\n            termination=hold.update(observe(state,out/'session.log',observer))\n            if termination:break\n        st.screen()"),
        ("require((out/'test.sav').read_bytes()==save,'input save mutated')", "(out/'termination298.json').write_text(json.dumps(termination or {'reason':'FIELD_OUTCOME' if status!='HOLD' else 'FRAME_BUDGET_UNCLASSIFIED','native_outcome':state['outcome'],'frame':state['frame'],'keys_sent_by_classifier':0},indent=2)+'\\n')\n    require((out/'test.sav').read_bytes()==save,'input save mutated')"),
    ]
    for a,b in edits:
        assert s.count(a)==1, 'unexpected accepted runner source';s=s.replace(a,b,1)
    out.mkdir(parents=True)
    (out/'lab.gba').symlink_to(parent/'lab.gba');(out/'host').symlink_to(parent/'host',target_is_directory=True)
    shutil.copyfile(Path(__file__).resolve().with_name('prompt_hold298.py'),out/'prompt_hold298.py')
    (out/'scenario.py').write_text(s)


if __name__=='__main__':install(sys.argv[1],sys.argv[2])
