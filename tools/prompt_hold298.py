"""Read-only classification for the controlled native battle laboratory.
No key injection, save mutation, or battle/AI/auditor edits. Fail closed on
unknown or changing data. A classification is a stop reason, not a win/loss
inference from a text message and not permission to acknowledge it.
"""
from pathlib import Path


def observe(state, log, auditor):
    """Return a stable-print fingerprint and public receipt, or None."""
    try:
        t=state['talk']; frame=state['frame']
        if not (state['valid'] and state['in'] and state['trainer']==430
                and state['flags']==13 and state['cb']==0x0808ff65
                and not any(state[k] for k in ('transition','fade','menu','savecb','task'))
                and t['frame']==frame and t['activeprinters']==1 and t['printervalid']
                and t['pstate'] in (2,3) and t['printer'] and t['pchar']
                and not any(t[k] for k in ('choice','keys','disabled','autoscroll'))):
            return None
        with Path(log).open('rb') as f:
            f.seek(max(0,Path(log).stat().st_size-2_000_000)); lines=f.read().decode('ascii','replace').splitlines()
        b=next((l.split()[2:] for l in reversed(lines) if l.startswith(f'B {frame} ')),None)
        x=next((l for l in reversed(lines) if l.startswith(f'X32 {frame} ')),None)
        if not b or not x or len(b)<49 or int(b[0],16)!=13:return None
        z=auditor.decode(x); mask=int(b[3],16)
        # Only an active native PRINTSTRING controller; never a choice/menu.
        if not (0<mask<16 and z['exec']==mask and z['count']==4 and z['flags']==13
                and z['frame']==frame and not any(z['keys'])):return None
        active=tuple(i for i in range(4) if mask&(1<<i))
        if not all((int(b[13+9*i+1],16)&255)==15 for i in active):return None
        if z['outcome']!=state['outcome']:return None
        mons=tuple((auditor.identity(z,i),auditor.u16(m,42),auditor.u16(m,46),
                    tuple(m[24:32]),tuple(m[37:41]),auditor.u32(m,84)) for i,m in enumerate(z['mons']))
        fp=(z['res'],z['turn'],z['party'],z['absent'],z['outcome'],z['side'],z['field'],
            active,t['printer'],t['pchar'],t['pstate'],t['pprompt'],mons)
        return fp,dict(frame=frame,turn=z['turn'],native_outcome=state['outcome'],active=list(active),
            printer_state=t['pstate'],printer=t['printer'],text_pointer=t['pchar'],
            hp=[v[1] for v in mons],party=list(z['party']))
    except (KeyError,IndexError,ValueError,TypeError,AssertionError,OSError):
        return None


class StablePrintHold:
    def __init__(self):self.previous=None;self.receipts=[]
    def update(self, observation):
        if observation is None:
            self.previous=None;self.receipts=[];return None
        fp,receipt=observation
        if self.previous!=fp or (self.receipts and receipt['frame']-self.receipts[-1]['frame']!=600):
            self.receipts=[]
        self.previous=fp;self.receipts.append(receipt)
        if len(self.receipts)<3:return None
        return dict(reason='NATIVE_OUTCOME_PRINT_PENDING' if receipt['native_outcome'] else 'STABLE_PRINTSTRING_HOLD',
            observations=self.receipts[-3:],stable_frames=1200,keys_sent_by_classifier=0)
