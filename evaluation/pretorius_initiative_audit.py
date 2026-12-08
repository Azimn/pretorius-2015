"""Offline audit of manually annotated conversation JSONL. No model calls.
Each row: visitor, reply, relevance (full/partial/repair), initiative
(none/unsolicited/requested), apt (bool), uptake (bool), abstain_required
(bool), continuity (bool or null). Annotations must be human or disclosed simulated.
"""
import json, sys
from collections import Counter

def audit(rows):
    counts=Counter(); streak=longest=0; replies=Counter()
    previous = None
    for r in rows:
        if r["visitor"] != previous:
            previous, streak = r["visitor"], 0
        rel=r['relevance']; init=r['initiative']
        if rel not in ('full','partial','repair') or init not in ('none','unsolicited','requested'): raise ValueError(r)
        counts[rel]+=1; counts[init]+=1
        streak=streak+1 if rel=='repair' else 0; longest=max(streak,longest)
        replies[r['reply'].strip().casefold()]+=1
        if init=='unsolicited':
            counts['apt_unsolicited']+=bool(r['apt'])
            counts['uptake']+=bool(r['uptake'])
        if r['abstain_required']:
            counts['abstention_opportunities']+=1
            counts['abstention_violations']+=init!='none'
        if r['continuity'] is not None:
            counts['continuity_opportunities']+=1
            counts['continuity_success']+=bool(r['continuity'])
    return dict(turns=len(rows),counts=dict(counts),longest_repair_streak=longest,repeated_replies={k:v for k,v in replies.items() if v>1})

if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('Usage: python pretorius_initiative_audit.py annotated.jsonl')
    with open(sys.argv[1],encoding='utf-8') as f: print(json.dumps(audit([json.loads(x) for x in f if x.strip()]),indent=2))
