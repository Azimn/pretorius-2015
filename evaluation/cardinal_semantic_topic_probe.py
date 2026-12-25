"""Fixed cross-domain probes, not fresh interviews or training."""
import json
from pach import Individual
from pach_unified import RecollectionVisit

CASES = (
    ("workshop","I would like to discuss repaired clocks."),
    ("arts","Can we talk about charming villains?"),
    ("arts","Let us discuss bad translations of good books."),
    ("household","I would like to discuss a garden too neatly arranged."),
    ("evidence","Can we talk about negative results?"),
    ("power","I would like to discuss a command phrased as a question."),
    ("creations","Let us discuss a creation that surprises its maker."),
    ("company","Can we talk about a guest who knows when to go?"),
    ("livelihood","I would like to discuss working for no pay."),
    ("places","Let us discuss a cellar used as a library."),
    ("legacy","Can we talk about the survival of a bad idea?"),
    ("unrelated","What time is the train?"),
    ("negation","I do not want to discuss repaired clocks."),
    ("ambiguous","Can we discuss a clock?"),
)
def main():
    for group,raw in CASES:
        v=RecollectionVisit(Individual(),"semantic-topic-probe")
        reply,trace=v.turn(raw)
        assert trace["calls"]==0 and v.history[-1]==(raw,reply)
        print(json.dumps(dict(group=group,visitor=raw,reply=reply,trace=trace),default=str),flush=True)
        if group not in {"unrelated","negation","ambiguous"}:
            q="Why?"
            reply,trace=v.turn(q)
            assert trace["calls"]==0 and v.history[-1]==(q,reply)
            print(json.dumps(dict(group=group,visitor=q,reply=reply,trace=trace),default=str),flush=True)
if __name__=="__main__":
    main()
