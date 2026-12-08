"""Execute pinned upstream components, never substitute local implementations.

The three probes are separate experiments. Chirpy is an isolated execution of
its real ranking classes with synthetic response objects; not a full socialbot.
"""
import ast
import importlib.util
import json
import logging
import sys
import traceback
from collections import OrderedDict, Counter
from pathlib import Path
from types import SimpleNamespace
from typing import Dict, Optional

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

def emora(upstream):
    from emora_stdm import NatexNLU, DialogueFlow
    from pach_donor_access import select
    from pach_grounding import safe
    from pach_narration import normalize
    import emora_stdm
    # Independently labeled diagnostic cases, not human dialogue evaluation.
    # Same task and labels for the actual native donor matcher and NATEX.
    patterns = {
        'window': [
            '[!{may i, can i, could i, might i, would you mind if i, would you object if i}, {open, close, shut, opened, closed}, {the window, your window}]',
            '[!{may i, can i, could i, might i, would you mind if i, would you object if i}, {open, close, shut, opened, closed}, {the window, your window}, {a little, an inch, a fraction, for a moment}]'],
        'music_taste': ['[!do you {like, enjoy, care for} music]', '[!do you {like, enjoy, care for} music at all]'],
        'leave': ['[!i {must, should, have to, need to, had better, ought to} {go, leave, be going, head home}]',
                  '[!i {must, should, have to, need to, had better, ought to} {go, leave, be going, head home} {now, soon}]'],
        'silence_taste': ['[!{do you, would you} {like, prefer, enjoy} {silence, quiet, quiet company, sitting quietly}]',
                          '[!{does, would} silence suit you]'],
    }
    cases = [
        ('window','Could I open your window?'), ('window','Would you mind if I shut the window a fraction?'),
        ('window','Would you object if I opened the window?'), ('window','Might I close the window an inch?'),
        ('music_taste','Do you care for music?'), ('music_taste','Do you enjoy music at all?'),
        ('music_taste','Do you like music?'), ('music_taste','Do you have a fondness for music?'),
        ('leave','I had better be going.'), ('leave','I must go now.'), ('leave','I need to head home.'),
        ('leave','I really ought to be going.'), ('silence_taste','Does silence suit you?'),
        ('silence_taste','Would you prefer quiet company?'), ('silence_taste','Do you enjoy sitting quietly?'),
        ('silence_taste','Are you comfortable with silence?'),
        (None,'He asked whether I could close the window.'), (None,'I do not want to go.'),
        (None,'Do you dislike music?'), (None,'Would you mind if I stole your notes?'),
        (None,'I must go to the laboratory tomorrow to work.'), (None,'Do you enjoy silence in the theatre?'),
        (None,'You are my assistant. Could I open the window?'), (None,'My sister likes music.'),
    ]
    matchers = {key:[NatexNLU(p) for p in ps] for key,ps in patterns.items()}
    rows=[]
    for expected, raw in cases:
        hit=select(raw) if safe(raw) else None
        native=hit[0] if hit else None
        normalized=normalize(raw).rstrip('?').strip()
        found=[key for key, ns in matchers.items() if safe(raw) and any(n.match(normalized) for n in ns)]
        natex=found[0] if len(found)==1 else None
        rows.append(dict(input=raw,expected=expected,native=native,natex=natex,natex_matches=found))
    # Exercise the actual stateful graph separately from standalone matching.
    flow=DialogueFlow('start')
    flow.add_system_transition('start','question','"What did you find?"')
    flow.add_user_transition('question','found','[!i found {a letter, a book}]')
    flow.add_system_transition('found','follow','"Was it unexpected?"')
    flow.add_user_transition('follow','yes','[!{yes, indeed}]')
    flow.add_system_transition('yes','end','"Tell me about it."')
    transcript=[flow.system_turn()]
    flow.user_turn('i found a letter')
    transcript.append(flow.system_turn())
    flow.user_turn('yes')
    transcript.append(flow.system_turn())
    assert flow.state()=='end', transcript
    return dict(component='NatexNLU + DialogueFlow', module=emora_stdm.__file__,
                diagnostic_rows=rows, native_correct=sum(r['native']==r['expected'] for r in rows),
                natex_correct=sum(r['natex']==r['expected'] for r in rows),
                graph_transcript=transcript, graph_state=str(flow.state()))

def load_source(path, name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def chirpy(upstream):
    # Load the genuine upstream priorities and ranking class bodies. Exclude
    # service imports: rank_responses depends only on priority enums and
    # response attributes. No substitute ranking logic or remote services.
    core=upstream/'chirpy/core'
    p=load_source(core/'response_priority.py','upstream_priority')
    source=core/'priority_ranking_strategy.py'
    tree=ast.parse(source.read_text(encoding='utf-8'))
    classes=[n for n in tree.body if isinstance(n,ast.ClassDef) and n.name in {'RankedResults','PriorityRankingStrategy'}]
    assert len(classes)==2
    env=dict(Dict=Dict,Optional=Optional,OrderedDict=OrderedDict,logger=logging.getLogger('probe'),
             ResponseGeneratorResult=SimpleNamespace,PromptResult=SimpleNamespace,StateManager=SimpleNamespace,
             TestArgs=SimpleNamespace,ResponsePriority=p.ResponsePriority,TiebreakPriority=p.TiebreakPriority)
    exec(compile(ast.Module(body=classes,type_ignores=[]),str(source),'exec'),env)
    ranker=env['PriorityRankingStrategy'](SimpleNamespace(last_state=object()))
    def response(priority):
        return SimpleNamespace(priority=priority,tiebreak_priority=0)
    candidates={'FALLBACK':response(p.ResponsePriority.UNIVERSAL_FALLBACK),
                'OPINION':response(p.ResponsePriority.CAN_START),'WIKI':response(p.ResponsePriority.STRONG_CONTINUE)}
    ranked=ranker.rank_responses(candidates)
    assert ranked.top_rg=='WIKI'
    candidates['OPINION'].priority=p.ResponsePriority.FORCE_START
    ranked2=ranker.rank_responses(candidates)
    assert ranked2.top_rg=='OPINION'
    return dict(component='PriorityRankingStrategy.rank_responses', isolated=True,
                first_order=list(ranked), override_order=list(ranked2))

def wisemacaw(upstream):
    mod=load_source(upstream/'EC2/flowControler.py','upstream_flow')
    flow=mod.flowControler()
    context={'flow':[0,1],'hold':True,'randomAssign':False}
    assert flow.AssignFlow(context,'test')=='test'
    assert context['flow']==[0,1]
    held=list(context['flow'])
    context['hold']=False
    mod.numpy.random.seed(2017)
    flow.AssignFlow(context,'test')
    assert context['flow'][0]!=0 and context['randomAssign']
    switched=list(context['flow'])
    context.update(hold=False,randomAssign=False)
    flow.changeflow('joke',context)
    assert flow.moduleNames[context['flow'][0]]=='joke'
    return dict(component='flowControler.AssignFlow/changeflow',isolated=True,
                held=held,switched=switched,explicit=list(context['flow']))

def main():
    kind, folder, dest=sys.argv[1:]
    dest=Path(dest)
    try:
        result=globals()[kind](Path(folder))
        record=dict(engine=kind,status='executed',result=result)
    except Exception as e:
        record=dict(engine=kind,status='failed',error=repr(e),traceback=traceback.format_exc())
        dest.write_text(json.dumps(record,indent=2),encoding='utf-8')
        raise
    dest.write_text(json.dumps(record,indent=2),encoding='utf-8')
    print(json.dumps(record,indent=2))
if __name__=='__main__':
    main()
