"""Actual upstream Emora graph, using read-only existing Pretorius dialogue.

Research comparator only. No generated character speech, private material,
external calls, or changes to the default runtime.
"""
import json
from emora_stdm import DialogueFlow, Ngrams
from emora_stdm.state_transition_dialogue_manager.macros_common import Normalize
from pach_opinions500 import BANK, REJOINDERS, BRIDGES, topic_key
from pach_private_life import BANK as LIFE
from pach_grounding import safe
from pach_habits import clauses
from pach_narration import normalize
from pach_donor_access import select

OPINIONS = tuple(map(topic_key, (
    'a perfectly obedient experiment', 'hearsay in the laboratory',
    'photographs as witnesses', 'an elegant explanation',
    'mistaking precision for accuracy', 'a beautiful inaccurate diagram',
    'working from drawings', 'a pupil overtaking his teacher',
    'envy of a former pupil', 'keeping a dead friend\'s letters',
    'a keepsake nobody else values',
)))
STORIES = {
    'painting': ('tell me about your painting', 'have you tried painting yourself', 'have you ever tried painting'),
    'concert': ('tell me about a concert', 'what concert do you remember', 'do you go to concerts'),
    'letters': ('what sort of letters do you keep', 'do you keep letters', 'tell me about your correspondence'),
    'wrong_chart': ('tell me about your wrong chart', 'what happened to the chart', 'have you ever made a mistaken chart'),
}
WHY = ('why', 'why is that', 'why do you say that', 'how so', 'what makes you say that', 'what is your reasoning', 'go on', 'tell me more')
CHALLENGE = ('i disagree', 'i disagree with you', 'i do not agree', 'i am not convinced', 'surely not', 'i cannot agree with that', 'that does not convince me')
RELATED = ('and what else', 'tell me something related', 'what does that bring to mind', 'where does that lead us', 'go on about that')
DETAIL = ('go on', 'tell me more', 'what happened next', 'and then', 'can you give an example', 'do go on')
RELEASE = ('never mind', 'let us leave that', 'let us drop the subject', 'enough about that', 'we need not talk about that')
RESUME = ('where were we', 'what were you saying', 'now where were we', 'shall we return to that', 'please continue')
TEA = ('may i have some tea', 'could i have a cup of tea', 'might i have some tea', 'can i have a little tea')
LEAVE = ('i must go', 'i had better be going', 'i should leave now', 'i have to go')
# A strict exact sequence of literal words, not an unbounded keyword match.
def natex(phrases):
    normalized=[]
    for phrase in phrases:
        variables={}
        Normalize().run(Ngrams(phrase,n=4),variables,[])
        normalized.append(variables['__user_utterance__'])
    return '[!{' + ', '.join(json.dumps(p,ensure_ascii=False) for p in dict.fromkeys(normalized)) + '}]'

def opinion_phrases(key):
    topic = BANK[key].topic
    names = tuple(dict.fromkeys((topic, key)))
    forms = ('what do you think of ', 'what do you make of ', 'what is your opinion of ',
             'what is your view on ', 'how do you feel about ', 'what about ',
             'what is your take on ', 'how would you assess ', 'what are your views regarding ')
    return tuple(f + name for f in forms for name in names)

def body(raw):
    # Preserve internal punctuation except commas after discourse markers.
    value=normalize(raw).rstrip('?').strip()
    return value.replace('now, where', 'now where')

class Experiment:
    def __init__(self):
        self.flow=DialogueFlow('root', initial_speaker=DialogueFlow.Speaker.USER)
        self.outputs={}
        self.recent=[]
        self._build()

    def _move(self, source, action, target, phrases, line, tag, score=1.0):
        event='event_'+source+'_'+action
        self.flow.add_user_transition(source,event,natex(phrases),score=score)
        self.flow.add_system_transition(event,target,json.dumps(line,ensure_ascii=False))
        self.outputs[event]=(line,tag)

    def _build(self):
        # State encodes which authored moves have already been used for this topic.
        op_states={}
        for i,key in enumerate(OPINIONS):
            bits=(1 if (key,'why') in REJOINDERS else 0) | (2 if (key,'challenge') in REJOINDERS else 0)
            op_states[key]={mask:'op_'+str(i)+'_'+str(mask) for mask in range(4) if mask & bits == mask}
        story_states={}
        for key in STORIES:
            card=LIFE[key]
            assert card.gate==0 and not card.private
            story_states[key]=['story_'+key+'_'+str(i) for i in range(len(card.detail)+1)]
        active=[s for states in op_states.values() for s in states.values()]+[s for states in story_states.values() for s in states]
        states=['root']+active+['paused_'+s for s in active]+['end']
        for s in states:
            if not self.flow.has_state(s):
                self.flow.add_state(s)
        self.flow.add_state('unknown')
        self.flow.set_error_successor('unknown','unknown')
        self.flow.add_system_transition('unknown','root','"ABSTAIN"')
        self.outputs['unknown']=(None,'abstain')
        # Scope is deliberately small. A topic may interrupt any current
        # activity; explicit new topic selection supersedes a suspended topic.
        for s in states:
            self.flow.set_error_successor(s,'unknown')
            if s=='end':
                continue
            for i,key in enumerate(OPINIONS):
                self._move(s,'topic_'+str(i),op_states[key][0],opinion_phrases(key),
                           BANK[key].speech,'opinion:'+key,score=2.0)
            for key,phrases in STORIES.items():
                self._move(s,'story_'+key,story_states[key][0],phrases,LIFE[key].opening[0],'story:'+key+':opening',score=2.0)
            self._move(s,'release','root',RELEASE,"Very well. We needn't stay with it.",'release',score=3.0)
            self._move(s,'leave','end',LEAVE,select('I must go.')[1],'leave',score=3.0)
            tea_target='paused_'+s if s in active else s
            self._move(s,'tea',tea_target,TEA,select('May I have some tea?')[1],'tea',score=3.0)
        for key,st in op_states.items():
            for mask,s in st.items():
                if 1 in st and not mask&1:
                    self._move(s,'why',st[mask|1],WHY,REJOINDERS[key,'why'],'why:'+key,score=4.0)
                if 2 in st and not mask&2:
                    self._move(s,'challenge',st[mask|2],CHALLENGE,REJOINDERS[key,'challenge'],'challenge:'+key,score=4.0)
                other=BRIDGES.get(key)
                if other in op_states:
                    self._move(s,'related',op_states[other][0],RELATED,BANK[other].speech,'opinion:'+other,score=4.0)
        for key,st in story_states.items():
            for i,s in enumerate(st[:-1]):
                self._move(s,'detail',st[i+1],DETAIL,LIFE[key].detail[i],'story:'+key+':detail:'+str(i),score=4.0)
        for s in active:
            # Resume with a short handoff, without repeating the previous story
            # line. The following turn can continue the exact former phase.
            self._move('paused_'+s,'resume',s,RESUME,'Now, where had we got to?','resume',score=4.0)

    def turn(self, raw):
        if not safe(raw) or len(clauses(raw))!=1:
            self.flow.set_state('root')
            self.flow.set_speaker(DialogueFlow.Speaker.USER)
            return None,dict(route='abstain',reason='authority, quotation or compound guard',calls=0)
        previous=str(self.flow.state())
        if previous=='end':
            return None,dict(route='abstain',reason='closed visit',calls=0)
        self.flow.user_turn(body(raw))
        event=str(self.flow.state())
        reply=self.flow.system_turn()
        line,tag=self.outputs[event]
        if line is None:
            return None,dict(route='abstain',reason='unrecognized',calls=0,previous=previous)
        # Validate that the actual upstream engine emitted the authored text.
        if reply!=line:
            raise RuntimeError('NLG changed authored speech: '+repr((reply,line)))
        if line in self.recent[-6:] and tag not in {'resume','tea'}:
            self.flow.set_state('root')
            return None,dict(route='abstain',reason='repeated authored line',calls=0)
        self.recent.append(line)
        return reply,dict(route=tag,calls=0,previous=previous,state=str(self.flow.state()))
