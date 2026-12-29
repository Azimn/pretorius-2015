"""Build immutable C99 repertoire from authoritative existing authored sources."""
from pathlib import Path
import sys,json,hashlib
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach_opinions500 import BANK,REJOINDERS,BRIDGES
keys=sorted(BANK); indices={k:i for i,k in enumerate(keys)}
def lit(s):
    if s is None:return "NULL"
    # ASCII escape every non-ASCII UTF-8 byte, fixed-width octal to avoid bleed.
    return '"'+''.join(chr(b) if 32<=b<127 and b not in (34,92) else f"\\{b:03o}" for b in s.encode())+'"'
out=['/* Generated from existing project-owned authored repertoire. Do not edit. */',
     'static const struct p99_card p99_cards[] = {']
for k in keys:
    c=BANK[k]
    out.append(' {'+', '.join([lit(k),lit(c.id),lit(c.speech),lit(REJOINDERS.get((k,'why'))),lit(REJOINDERS.get((k,'challenge'))),str(indices[BRIDGES[k]]) if k in BRIDGES else '-1'])+'},')
out+=['};','static const unsigned short p99_ids[] = {',','.join(str(indices[k]) for k in sorted(keys,key=lambda k:BANK[k].id)),'};']
(p/'bank.inc').write_text('\n'.join(out)+'\n')
