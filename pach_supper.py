"""Small table-driven, visitor-bound social exchange donor."""
import re
from pach_concert import ConcertVisit
from pach_observation import _QUOTED

SUPPER = "hybrid-integrated-supper-offline"

# (allowed preceding stages, next stage, full utterance pattern, original reply)
# None denotes an opening, not a wildcard. All other edges require adjacency.
EDGES = (
    ((None,), "opening", r"Our hostess at supper last night (?:forbade|prohibited) any discussion of politics\. Naturally it was the only thing anyone wanted to discuss\.",
     "Forbidden subjects have a peculiar attraction. Had politics already spoiled the soup?"),
    (("opening",), "detail", r"She was quite serious\. We had been arguing over the soup\.",
     "A poor accompaniment to soup. What was the argument about?"),
    (("opening","detail"), "issue", r"The argument was about a local election, not about anything that could be settled at dinner\.",
     "Then there was little profit in pursuing it. Did anyone find a more entertaining subject?"),
    (("opening","detail","issue"), "answer", r"Nobody wanted to quarrel with her, so we spent the next half hour discussing the weather\.",
     "Half an hour of weather! I should almost prefer the election."),
    (("opening","detail","issue","answer"), "challenge", r"I rather think she was entitled to a peaceful evening\.",
     "Certainly. It was her table, after all. Peace need not require the abolition of wit."),
    (("answer","challenge"), "close", r"At any rate the pudding was excellent\.",
     "Then the evening was not altogether wasted."),
)
RULES = tuple((prev,stage,re.compile(pattern,re.I),line) for prev,stage,pattern,line in EDGES)

def select_edge(rules, previous, utterance):
    """Return only a uniquely admissible complete edge, never a partial match."""
    hits=[(next_stage,line) for prev,next_stage,pattern,line in rules
          if previous in prev and pattern.fullmatch(utterance)]
    return hits[0] if len(hits)==1 else None

class SupperVisit(ConcertVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._supper_exchange=None

    def turn(self,text):
        raw=text.strip()
        binding=self._question_binding()
        pending,self._supper_exchange=self._supper_exchange,None
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply) and not _QUOTED.search(raw)):
            return reply,trace
        previous,origin=(pending[1],pending[2]) if pending and pending[0]==binding else (None,raw)
        edge=select_edge(RULES,previous,raw)
        # New explicit opening can replace an active conversation.
        if edge is None and previous is not None:
            edge=select_edge(RULES,None,raw)
            if edge is not None: origin=raw
        if edge is None:
            return reply,trace
        stage,line=edge
        self.history[-1]=(raw,line)
        if stage!="close":
            self._supper_exchange=(self._question_binding(),stage,origin)
        trace.update(route="supper",superseded_route="repair",retrieved=["supper:"+stage],
                     covered=[0],unhandled=[],answer_kind=stage,origin=origin,
                     answer_source="visitor_statement",verified_fact=False,commitment_created=False)
        return line,trace
