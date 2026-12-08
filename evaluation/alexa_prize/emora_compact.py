"""Compact actual Emora STDM comparator across the existing repertoire.

NATEX captures the topic of an explicit opinion inquiry. A read-only index
resolves unique labels; existing public life regexes remain the entry detector
for those cards. The actual upstream DialogueFlow owns each thread's progression.
No all-to-all topic graph, generated beliefs, private disclosure or default change.
"""
import json
from collections import defaultdict
from emora_stdm import NatexNLU, DialogueFlow, Ngrams
from emora_stdm.state_transition_dialogue_manager.macros_common import Normalize
from pach_opinions500 import BANK, REJOINDERS, BRIDGES
from pach_private_life import BANK as LIFE, match as life_match
from pach_film_opinions import normalize as life_normalize
from pach_grounding import safe
from pach_habits import clauses
from pach_donor_access import select
from emora_extended import (Experiment, STORIES, WHY, CHALLENGE, RELATED, DETAIL,
                            RELEASE, RESUME, TEA, LEAVE, body)

def normalized(text):
    variables={}
    Normalize().run(Ngrams(text,n=4),variables,[])
    return variables['__user_utterance__']

PUBLIC={k:c for k,c in LIFE.items() if c.gate==0 and not c.private}
LABELS=defaultdict(set)
for key,card in BANK.items():
    for name in {key,card.topic}:
        LABELS[normalized(name)].add(key)

ENTRY=NatexNLU('[!{what do you think of, what do you make of, what is your opinion of, what is your view on, how do you feel about, what about, what is your take on, how would you assess, what are your views regarding, what is your opinion on, what are your thoughts on, what do you think about, what is your position on, how do you regard}, $SUBJECT=/[a-z0-9 ]+/]')

def entry(raw):
    if not safe(raw) or len(clauses(raw))!=1:
        return None
    text=normalized(body(raw))
    life=life_match(life_normalize(raw))
    # A restricted or ambiguous source cannot be overridden by a public route.
    if life and life.id not in PUBLIC:
        return None
    vars={}
    candidates=set()
    if raw.rstrip().endswith('?') and ENTRY.match(text,vars=vars):
        for key in LABELS.get(vars.get('SUBJECT','').strip(),()):
            candidates.add(('opinion',key))
    if life:
        candidates.add(('story',life.id))
    for key,phrases in STORIES.items():
        if key in PUBLIC and text in {normalized(p) for p in phrases}:
            candidates.add(('story',key))
    return next(iter(candidates)) if len(candidates)==1 else None

class Thread(Experiment):
    def __init__(self,kind,key,opening=None):
        self.kind,self.key,self.opening=kind,key,opening
        self.flow=DialogueFlow('root',initial_speaker=DialogueFlow.Speaker.USER)
        self.outputs={}
        self._build()

    def _build(self):
        key=self.key
        if self.kind=='opinion':
            card=BANK[key]
            bits=(1 if (key,'why') in REJOINDERS else 0)|(2 if (key,'challenge') in REJOINDERS else 0)
            active={i:'phase_'+str(i) for i in range(4) if i&bits==i}
            opening=card.speech
            tag='opinion:'+key
        elif self.kind=='story':
            card=PUBLIC[key]
            active={i:'phase_'+str(i) for i in range(len(card.detail)+1)}
            opening=card.opening[0]
            tag='story:'+key+':opening'
        else:
            active={}
            opening=tag=None
        for s in list(active.values())+['paused_'+s for s in active.values()]+['end','unknown','bridge']:
            if not self.flow.has_state(s):
                self.flow.add_state(s)
        self.flow.add_system_transition('unknown','root','"ABSTAIN"')
        self.outputs['unknown']=(None,'abstain')
        self.flow.set_error_successor('unknown','unknown')
        if self.opening and active:
            self._move('root','open',active[0],(normalized(body(self.opening)),),opening,tag,score=5.)
        for s in ['root']+list(active.values())+['paused_'+s for s in active.values()]:
            self.flow.set_error_successor(s,'unknown')
            self._move(s,'release','root',RELEASE,"Very well. We needn't stay with it.",'release',score=3.)
            self._move(s,'leave','end',LEAVE,select('I must go.')[1],'leave',score=3.)
            self._move(s,'tea','paused_'+s if s in active.values() else s,TEA,select('May I have some tea?')[1],'tea',score=3.)
        for i,s in active.items():
            if self.kind=='opinion':
                for bit,act,phrases in [(1,'why',WHY),(2,'challenge',CHALLENGE)]:
                    if not i&bit and i|bit in active:
                        self._move(s,act,active[i|bit],phrases,REJOINDERS[key,act],act+':'+key,score=4.)
                if key in BRIDGES:
                    other=BRIDGES[key]
                    self._move(s,'related','bridge',RELATED,BANK[other].speech,'opinion:'+other,score=4.)
                if not i&1 and i|1 in active:
                    self._move('paused_'+s,'resume',active[i|1],RESUME,REJOINDERS[key,'why'],'why:'+key,score=4.)
                else:
                    self._move('paused_'+s,'resume',s,RESUME,'We were speaking of '+BANK[key].topic+'.','resume',score=4.)
            else:
                if i+1 in active:
                    self._move(s,'detail',active[i+1],DETAIL,card.detail[i],'story:'+key+':detail:'+str(i),score=4.)
                    self._move('paused_'+s,'resume',active[i+1],RESUME,card.detail[i],'story:'+key+':detail:'+str(i),score=4.)
                else:
                    # At the end there is no licensed extra story.
                    self._move('paused_'+s,'resume',s,RESUME,"I think that was all I had to say on the matter.",'resume',score=4.)

    def step(self,raw):
        self.flow.user_turn(body(raw))
        event=str(self.flow.state())
        line,tag=self.outputs[event]
        reply=self.flow.system_turn()
        if line is not None and reply!=line:
            raise RuntimeError('upstream NLG changed authored speech: '+repr((reply,line)))
        return line,tag

class CompactExperiment:
    def __init__(self):
        self.thread=None
        self.closed=False
        self.recent=[]

    def abstain(self,reason):
        self.thread=None
        return None,dict(route='abstain',reason=reason,calls=0)

    def turn(self,raw):
        if self.closed:
            return self.abstain('closed visit')
        if not safe(raw) or len(clauses(raw))!=1:
            return self.abstain('authority, quotation or compound guard')
        life=life_match(life_normalize(raw))
        if life and life.id not in PUBLIC:
            return self.abstain('restricted life card')
        start=entry(raw)
        if start:
            self.thread=Thread(*start,opening=raw)
        elif self.thread is None:
            self.thread=Thread('root','root')
        thread=self.thread
        line,tag=thread.step(raw)
        if line is None:
            return self.abstain('no licensed transition')
        if line in self.recent[-6:] and tag not in {'tea','resume'}:
            return self.abstain('repeated authored line')
        state=str(thread.flow.state())
        if tag=='leave':
            self.closed=True
            self.thread=None
        elif tag=='release':
            self.thread=None
        elif state=='bridge':
            other=tag.split(':',1)[1]
            self.thread=Thread('opinion',other)
            self.thread.flow.set_state('phase_0')
            self.thread.flow.set_speaker(DialogueFlow.Speaker.USER)
        self.recent.append(line)
        return line,dict(route=tag,calls=0,state=state)
