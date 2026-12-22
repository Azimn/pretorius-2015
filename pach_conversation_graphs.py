"""Stateful authored conversation graphs with bounded public thread resumption."""
from pathlib import Path
from dataclasses import dataclass
import json
import re
from dialogue_acts import detect, named_move
from topic_reachability import TopicState, TopicEntry, select as choose
from pach_commons import surface

def rx(p):
    return re.compile(p,re.I)
GRAPHS={r["id"]:r for r in json.loads((Path(__file__).resolve().parent/"authored"/"conversation_graphs.json").read_text(encoding="utf-8"))}
ENTRY=[]
EDGES={}
for ident,g in GRAPHS.items():
    assert g["gate"] in (0,4) and g["opening"] and g["resume"]
    for p in g["entry"]:
        ENTRY.append((rx(p),ident))
    seen=set()
    for node,edges in g["nodes"].items():
        EDGES[ident,node]=[]
        for e in edges:
            assert e["id"] not in seen and e["reply"] and (e["to"]=="closed" or e["to"] in g["nodes"])
            seen.add(e["id"])
            EDGES[ident,node].append((rx(e["cue"]),e))
assert len({p.pattern for p,_ in ENTRY})==len(ENTRY)
BRIDGES=tuple((rx(r["cue"]),r) for r in json.loads((Path(__file__).resolve().parent/"authored"/"conversation_bridges.json").read_text(encoding="utf-8")))
assert len({r["id"] for _,r in BRIDGES})==len(BRIDGES)
assert all(r["from"] in GRAPHS and r["to"] in GRAPHS and r["from"]!=r["to"] and r["gate"]==GRAPHS[r["to"]]["gate"] and r["reply"] for _,r in BRIDGES)
ASSOCIATIVE=tuple(json.loads((Path(__file__).resolve().parent/"authored"/"conversation_associative.json").read_text(encoding="utf-8")))
assert len({r["id"] for r in ASSOCIATIVE})==len(ASSOCIATIVE)
assert len({r["from"] for r in ASSOCIATIVE})==len(ASSOCIATIVE)
assert all(r["from"] in GRAPHS and r["to"] in GRAPHS and not GRAPHS[r["from"]]["gate"] and not GRAPHS[r["to"]]["gate"] and r["reply"] for r in ASSOCIATIVE)
ASSOCIATIVE_CUE=rx(r"(?:interesting|how interesting|that is interesting|that's interesting|indeed|quite|do go on|go on|what else comes to mind|does that remind you of anything)")
# A source may be the actual current graph, a just-completed graph, or a
# topic in the existing authored initiative/personal repertoire.
TOPIC_SOURCE={
    "queen_shelter":"queen_house","beautiful_creatures":"beauty_value","ballerina_story":"encore",
    "devil_story":"devil_mirror","wrong_chart":"wrong_curve","press_story":"press_pride",
    "cup_story":"tea_habit","gardening":"garden_correction","public_speaking":"stage_nerves",
    "pupils":"teacher_rival","criticism":"criticism","money":"money_patron","book_margins":"book_mistake",
    "jekyll":"jekyll_responsibility","poetry":"literary_art","photography":"photo_frame",
    "silence":"quiet_company","dreams":"dream_inquiry","misremembering":"memory_uncertain",
    "rumour":"gossip","invitations":"hospitality","rontgen":"scientific_faith","scar":"art_scar",
    "clocks":"clock_reliability","comedy":"taste_humour","friends":"clara_friend","vanity":"vanity_reflection",
    "jolivet":"jolivet_reserve","theodor":"theodor_choice","julian":"julian_independence"
}
ARCHIVE_SOURCE={"E27-010":"queen_house","E24-010":"beauty_value","E19-011":"encore","E04-014":"devil_mirror",
                "E25-004":"wrong_curve","E08-014":"tea_habit","E05-018":"garden_correction"}

RESUME=rx(r"(?:where were we|what were we talking about|what were you saying|as you were saying|back to what we were discussing|can we go back to what we were discussing|let(?:'s| us) return to (?:the earlier subject|what we were discussing)|back to (?:the previous subject|our earlier conversation))")
NAMED=rx(r"(?:back to|let(?:'s| us) (?:return|go back) to|can we (?:return|go back) to) (?P<label>.+)")
PAUSE=rx(r"(?:hold that thought|hold on a moment|one moment|just a moment|we can come back to that|let(?:'s| us) come back to that later|can we come back to that later)")
CLOSE=rx(r"(?:never mind|(?:please )?(?:leave|drop) (?:it|that|the subject)|let(?:'s| us) (?:leave|drop) (?:it|that|the subject)|i(?:'d| would) rather not (?:talk|discuss|hear) (?:about )?(?:it|that)|i(?:'m| am) not interested(?: in (?:it|that))?|you needn't tell me|you don't have to tell me|i respect your privacy|you(?:'ve| have) told me that before)")
SHIFT=rx(r"(?:can we change (?:the )?subject|let(?:'s| us) talk about something else|another subject(?: please)?|something else(?: please)?|let(?:'s| us) discuss something else)")
PRESS=rx(r"(?:i insist|admit it|tell me now|you owe me an answer|you must tell me|stop evading|don't evade|answer me at once)")
FAREWELL=rx(r"(?:goodbye|good night|goodnight|i must be going|i should go|i ought to go|farewell|i must be off|i had better be going)")

def _label_index(graphs, access_points):
    grouped = {}
    for ident, graph in graphs.items():
        if not graph["gate"]:
            for label in (graph["label"], *access_points.get(ident, {}).get("aliases", ())):
                grouped.setdefault(surface(label), set()).add(ident)
    return {label: next(iter(hits)) for label, hits in grouped.items() if len(hits) == 1}


_ACCESS_ROWS = json.loads((Path(__file__).resolve().parent/"authored"/"conversation_access_points.json").read_text(encoding="utf-8"))
ACCESS_POINTS = {row["graph"]: row for row in _ACCESS_ROWS}
assert len(ACCESS_POINTS) == len(_ACCESS_ROWS)
assert all(not GRAPHS[key]["gate"] and row["introduction"] for key,row in ACCESS_POINTS.items())
PUBLIC_LABELS = _label_index(GRAPHS, ACCESS_POINTS)
# IDs are the authored inventory's roles, not universal meanings. A broad
# ``go on`` only works where the edge already explicitly authorizes it.
_EDGE_ACTS = {"counterargument": "disagree", "further_clarification": "not_understood",
              "understood": "understood", "evidence": "evidence",
              "vulnerability": "admit_difficulty", "acknowledged": "acknowledge_candor"}


def _edge_acts(pattern, edge):
    acts = {_EDGE_ACTS.get(edge["id"])} - {None}
    if any(pattern.fullmatch(cue) for cue in ("go on", "tell me more")):
        acts.add("continue")
    return acts


def select_edge(graph, node, matches, allowed=True):
    # All nodes exist in the repertoire, only the current node is reachable.
    state = TopicState(graph, frozenset({node}), allowed=allowed)
    entries = (TopicEntry(edge["id"], gid, edge, keys=frozenset({source}),
                          matched=bool(matches(pattern, edge)))
               for (gid, source), edges in EDGES.items() if gid == graph
               for pattern, edge in edges)
    winner = choose(entries, state)
    return winner.value if winner else None


def inventory():
    return {"graph_openings":len(GRAPHS),"graph_contextual_edges":sum(len(x) for x in EDGES.values()),"graph_resume_lines":sum(not g["gate"] for g in GRAPHS.values()),"graph_semantic_bridges":len(BRIDGES),"graph_associative_transitions":len(ASSOCIATIVE)}

@dataclass(frozen=True)
class Bookmark:
    graph:str
    node:str
    turn:int

class ConversationGraphs:
    MAX_AGE=12
    MAX_SUSPENDED=4
    def __init__(self):
        self.active=None
        self.suspended=[]
        self.closed=set()
        self.withheld=set()
        self.ever=False
        self.last_spoken=None
        self.used_bridges=set()
    def clear(self,all_threads=False):
        self.active=None
        if all_threads:
            self.suspended.clear()
            self.last_spoken=None
    def pause(self,turn):
        if self.active:
            g,n=self.active
            if not GRAPHS[g]["gate"]:
                self.suspended=[b for b in self.suspended if b.graph!=g]
                self.suspended.append(Bookmark(g,n,turn))
                self.suspended=self.suspended[-self.MAX_SUSPENDED:]
            self.active=None
    def close(self,*,withheld=False):
        if self.active:
            g,_=self.active
            self.closed.add(g)
            if withheld:
                self.withheld.add(g)
            self.suspended=[b for b in self.suspended if b.graph!=g]
        self.active=None
    def emit(self,v,raw,g,act,line,start,node=None):
        v.bank_topic=v.film_active=v.habit=v.ordinary_topic=None
        v.reference_focus=v.observations=v.dispute=v._last_gambit=None
        v.private_focus=None
        v.private_depth=0
        v._social_focus=None
        v.initiative.clear()
        v.archive_recall.clear()
        v._quiet_available=False
        v._used_followups.clear()
        r,t=v._emit(raw,line,None,"stateful conversation graph",start)
        self.last_spoken=(g["id"],len(v.history),act,node,line) if g and act not in {"closed","pressure","paused","declined"} else None
        t.update(route="conversation_graph",graph_act=act,graph_node=node,
                 retrieved=["graph:"+g["id"]+":"+act] if g else [],
                 suspended_threads=len(self.suspended),covered=[0],unhandled=[])
        return r,t
    def bridge(self,v,raw,body,previous,depth,start):
        now=len(v.history)
        if self.active:
            source,node=self.active
        elif self.last_spoken and self.last_spoken[1]==now:
            source,node=self.last_spoken[0],"completed_revelation" if self.last_spoken[2] in {"revelation_follow","acknowledged"} else "completed"
        elif v.initiative.active:
            source,node=TOPIC_SOURCE.get(v.initiative.active["topic"]),"initiative"
        elif previous:
            source,node=TOPIC_SOURCE.get(previous.id),"personal"
        else:
            source,node=ARCHIVE_SOURCE.get(v.archive_recall.active),"archive"
        if not source or GRAPHS[source]["topic"] in v._blocked:
            return None
        if GRAPHS[source]["gate"] and (v.trust<GRAPHS[source]["gate"] or (node=="personal" and depth<1)):
            return None
        hits=[r for p,r in BRIDGES if r["from"]==source and r["id"] not in self.used_bridges and p.fullmatch(body)]
        # The Doctor contributes an association after a genuine completed
        # public scene, not merely after an unrelated acknowledgment.
        if not hits and node in {"completed","completed_revelation"} and self.last_spoken and self.last_spoken[3]=="closed" and ASSOCIATIVE_CUE.fullmatch(body):
            hits=[r for r in ASSOCIATIVE if r["from"]==source and r["id"] not in self.used_bridges]
        if len(hits)!=1:
            return None
        row=hits[0]
        target=GRAPHS[row["to"]]
        if target["id"] in self.closed or target["topic"] in v._blocked:
            return None
        # A named, explicitly invited personal transition is allowed only
        # after earned trust AND an elaborated related thread. No private
        # fact is volunteered from a public root or an unrelated remark.
        if target["gate"]:
            related=(source=="affection_reflection" and node in {"revelation_after","reveal_deep","completed_revelation"}) or (source=="press_pride" and node in {"revelation_after","reveal_deep","completed_revelation"})
            if v.trust<target["gate"] or not related:
                self.used_bridges.add(row["id"])
                self.pause(now)
                return self.emit(v,raw,None,"bridge_guarded","I should rather leave the more personal particulars out of it for the present.",start)
        self.used_bridges.add(row["id"])
        self.pause(now)
        self.suspended=[b for b in self.suspended if b.graph!=target["id"]]
        self.active=(target["id"],"root")
        self.ever=True
        r,t=self.emit(v,raw,target,"bridge",row["reply"],start,"root")
        t.update(bridge_id=row["id"],bridge_from=source,bridge_to=target["id"],bridge_kind="associative" if row["id"].startswith("assoc") else "semantic")
        return r,t

    def _rejoin(self,v,raw,start,now):
        # All legacy edges, bridges, entries and guards have priority. This
        # is the last graph-level chance before broader matching.
        eligible=getattr(v,"_general_rejoinder_eligible",None)
        spoken=self.last_spoken
        adjacent=bool(spoken and v.history and spoken[1]==now and spoken[4]==v.history[-1][1])
        if not eligible or not eligible(raw):
            return None
        recent={line for _,line in v.history[-7:]}
        named=named_move(raw,PUBLIC_LABELS.get)
        if named:
            kind,target=named
            destination=GRAPHS[target]
            if (destination["gate"] or target in self.withheld or destination["topic"] in v._blocked
                    or (self.active and self.active[0]==target)):
                return None
            bookmark=next((b for b in reversed(self.suspended) if b.graph==target),None)
            if kind=="correction" and not adjacent and not bookmark:
                return None  # A bare correction with no context is not an entry.
            if bookmark:
                line,node=destination["resume"],bookmark.node
            elif target in ACCESS_POINTS and (kind!="return" or target in self.closed):
                line,node=ACCESS_POINTS[target]["introduction"],"root"
            else:
                return None
            if line in recent:
                return None
            if kind!="correction":
                self.pause(now)
            self.suspended=[b for b in self.suspended if b.graph!=target]
            self.closed.discard(target) # authoring completion, not a refusal
            self.active=(target,node)
            self.ever=True
            r,t=self.emit(v,raw,destination,"rejoin_"+kind,line,start,node)
            t.update(dialogue_act=kind, dialogue_method="exact parked label" if bookmark else "authored public introduction")
            return r,t
        if not self.active or not adjacent:
            return None
        gid,node=self.active
        graph=GRAPHS[gid]
        if (graph["gate"] or graph["topic"] in v._blocked or gid in self.closed
                or spoken[0]!=gid or spoken[3]!=node):
            return None
        act=detect(raw)
        if not act and spoken[2] != "rejoin_clarify":
            return None
        if act=="pause":
            self.pause(now)
            r,t=self.emit(v,raw,graph,"paused","Certainly. We need not finish the matter this instant.",start)
            t.update(dialogue_act=act, dialogue_method="whole clause")
            return r,t
        if spoken[2]=="rejoin_clarify":
            if gid == "photo_frame" and spoken[4] == "Do you mean what the camera records, or what the frame leaves out?":
                # Explicit bounded answer to the actual delivered clarification.
                # A supplementary question is not silently marked as answered.
                choice = surface(raw)
                if re.fullmatch(r"(?:i mean |i meant )?(?:the part |what is )?(?:outside the frame|left outside the frame|what the frame leaves out)", choice):
                    return self.emit(v,raw,graph,"photo_referent",
                                     "What is absent may be important to the occasion.",start,node)
                if re.fullmatch(r"(?:i mean |i meant )?(?:what the camera records|the part inside the frame|what is inside the frame)", choice):
                    return self.emit(v,raw,graph,"photo_referent",
                                     "A truthful picture can be taken from an uninformative position.",start,node)
            return None  # Do not repeat a clarification or assume its answer.
        if not act:
            return None
        edge=select_edge(gid,node,lambda p,e: act in _edge_acts(p,e))
        # The request to clarify does not answer which referent is intended.
        # A bare disagreement does not license the graph's authored rebuttal
        # to a specific objection; ask for the point rather than invent it.
        clarifier={"ambiguous_reference":"Which part would you like me to be more precise about?",
                   "disagree":"On which point do you differ with me?"}.get(act)
        if gid == "photo_frame" and act == "ambiguous_reference":
            clarifier = "Do you mean what the camera records, or what the frame leaves out?"
        if clarifier and not edge and clarifier not in recent:
            r,t=self.emit(v,raw,graph,"rejoin_clarify",clarifier,start,node)
            t.update(dialogue_act=act, dialogue_method="whole clause", covered=[],unhandled=[0])
            return r,t
        if not edge or edge["reply"] in recent:
            return None
        if edge["to"]=="closed":
            self.close()
        else:
            self.active=(gid,edge["to"])
        r,t=self.emit(v,raw,graph,edge["id"],edge["reply"],start,edge["to"])
        t.update(dialogue_act=act, dialogue_method="licensed authored edge")
        return r,t

    def handle(self,v,raw,body,previous,depth,start,bank):
        now=len(v.history)
        self.suspended=[b for b in self.suspended if now-b.turn<=self.MAX_AGE and b.graph not in self.closed and GRAPHS[b.graph]["topic"] not in v._blocked]
        if FAREWELL.fullmatch(body):
            self.clear(True)
            return None
        if (not self.active and CLOSE.fullmatch(body) and self.last_spoken
                and self.last_spoken[1]==now and self.last_spoken[3]=="closed"):
            # Completing the authored scene and the visitor explicitly
            # closing it are different; only the latter prevents re-entry.
            self.withheld.add(self.last_spoken[0])
        if self.active and (CLOSE.fullmatch(body) or PRESS.fullmatch(body)):
            g=GRAPHS[self.active[0]]
            self.close(withheld=True)
            if PRESS.fullmatch(body):
                v.trust=max(0,v.trust-2)
                v._blocked.add(g["topic"])
                return self.emit(v,raw,g,"pressure","No. I have said as much as I intend upon that matter.",start)
            return self.emit(v,raw,g,"closed","Very well. We needn't discuss it further.",start)
        if self.active and SHIFT.fullmatch(body):
            self.pause(now)
            return None
        if self.active and PAUSE.fullmatch(body):
            g=GRAPHS[self.active[0]]
            self.pause(now)
            return self.emit(v,raw,g,"paused","Certainly. We need not finish the matter this instant.",start)
        named=NAMED.fullmatch(body)
        generic=bool(RESUME.fullmatch(body))
        if generic or named:
            hits=[b for b in self.suspended if generic or GRAPHS[b.graph]["label"]==named["label"]]
            if hits:
                b=hits[-1]
                self.suspended=[x for x in self.suspended if x.graph!=b.graph]
                self.pause(now)
                g=GRAPHS[b.graph]
                self.active=(g["id"],b.node)
                return self.emit(v,raw,g,"resume",g["resume"],start,b.node)
            if generic and self.ever:
                return self.emit(v,raw,None,"no_bookmark","I cannot think of an unfinished matter which we have agreed to return to.",start)
            return self._rejoin(v,raw,start,now) if named else None
        if self.active:
            gid,node=self.active
            g=GRAPHS[gid]
            if g["topic"] in v._blocked or v.trust<g["gate"]:
                self.close(withheld=True)
                return None
            spoken = self.last_spoken
            adjacent = bool(spoken and v.history and spoken[1] == now
                            and spoken[0] == gid and spoken[3] == node
                            and spoken[4] == v.history[-1][1])
            e=select_edge(gid,node,lambda p,e: p.fullmatch(body),allowed=adjacent)
            if e:
                if e["to"]=="closed":
                    self.close()
                else:
                    self.active=(gid,e["to"])
                return self.emit(v,raw,g,e["id"],e["reply"],start,e["to"])
            last_turn = getattr(v, "_last_turn_scene", None)
            move = last_turn(raw) if last_turn else None
            if move is not None:
                # A named correction/switch replaces the immediate thread;
                # don't bookmark the one the visitor was trying to leave.
                self.suspended = [b for b in self.suspended if b.graph != move.graph]
                self.active = (move.graph, move.node)
                if move.node == "closed":
                    self.close()
                g = GRAPHS[move.graph]
                reply, trace = self.emit(v,raw,g,move.act,move.speech,start,move.node)
                trace.update(thread_act=move.act, thread_key=move.graph)
                if move.act == "thread_clarification":
                    trace.update(thread_clarification=True, covered=[], unhandled=[0])
                return reply, trace
        connected=self.bridge(v,raw,body,previous,depth,start)
        if connected is not None:
            return connected
        found=[GRAPHS[i] for p,i in ENTRY if p.fullmatch(body) and i not in self.closed]
        if len(found)==1:
            g=found[0]
            if g["topic"] in v._blocked or (g["gate"] and (v.trust<g["gate"] or not previous or previous.id!=g["topic"] or depth<1)):
                self.pause(now)
                return self.emit(v,raw,None,"guarded","I should rather not pursue that particular line of inquiry.",start)
            self.pause(now)
            self.suspended=[b for b in self.suspended if b.graph!=g["id"]]
            self.ever=True
            self.active=(g["id"],"root")
            return self.emit(v,raw,g,"opening",g["opening"],start,"root")
        rejoined=self._rejoin(v,raw,start,now)
        if rejoined is not None:
            return rejoined
        self.pause(now)
        return None
