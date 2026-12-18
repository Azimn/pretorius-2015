"""Optional conversation-first recall of existing public character material.

A visitor's recognized narrative and its immediate continuation can remind
the Doctor of a related, already-authored experience. No new biography,
memory writes, trust credit, or private disclosure is generated.
"""
import re
from dataclasses import dataclass
from pach_conversation_access import normal
from pach_private_life import BANK, STORIES
from pach_visitor_narrative import FRAMES
from pach_identity_boundary import inspect as inspect_identity
from pach_observation import _QUOTED

@dataclass(frozen=True)
class Link:
    frame: str
    cue: str
    card: str
    opening: int
    detail: int
    follow: str
    reaction: str | None = None

LINKS = (
    # Scientific comparison may call to mind an already-authored account
    # of an unreliable measurement. The loan alone cannot license it.
    Link("visitor_borrow", r"\b(?:microscope|thermometer|barometer|calipers|callipers)$",
         "wrong_chart", 0, 0,
         r"what happened to the chart|what happened on the second reading|what was wrong with the thermometer|what was wrong with the curve",
         reaction="loan_examination"),
    Link("unexpected_meeting", r"\b(?:teacher|colleague|doctor|friend|gentleman)\b", "forgotten_colleague", 1, 0, r"who do you remember|can you give an example|which colleague"),
    Link("unexpected_letter", r"\bletter\b", "letters", 2, 1, r"what sort of letters|what sort of notes|which letters do you keep"),
    Link("found_item", r"\b(?:photograph|diary|journal|notebook|portrait)\b", "misremembering", 2, 0, r"can you give an example|when did that happen to you|what did you misremember"),
    Link("found_item", r"\b(?:book|letter)\b", "letters", 2, 1, r"what sort of letters|what sort of notes|which letters do you keep"),
    Link("visitor_attempt", r"\b(?:painting|drawing)\b", "painting", 0, 1, r"what did you learn about painting|what did the artist say|have you tried painting yourself"),
    Link("visitor_attempt", r"\b(?:music|violin|piano)\b", "concert", 1, 0, r"what performance do you remember|tell me about a concert|what concert do you remember"),
    Link("visitor_success", r"\b(?:paper|essay)\b", "offprint_story", 2, 0, r"what was wrong with the printing|what did the printer do|what happened with your first publication"),
    Link("visitor_success", r"\b(?:painting|drawing)\b", "painting", 0, 1, r"what did you learn about painting|what did the artist say|have you tried painting yourself"),
    Link("visitor_repair", r"\b(?:instrument|clock|watch|camera)\b", "wrong_chart", 1, 0, r"what happened to the chart|what happened on the second reading|what was wrong with the thermometer"),
    Link("visitor_repair", r"\bsewing machine\b", "needlework", 0, 0, r"what have you made with a needle|have you tried embroidery|what did you embroider"),
    Link("visitor_hearsay", r"\b(?:ghost|haunted)\b", "widow_story", 0, 0, r"what happened at the supper|what did the widow do|did the demonstration take place"),
    Link("visitor_read", r"\b(?:science|medicine)\b", "press_story", 1, 1, r"what did the newspaper say|what was disagreeable about it|what was in the article"),
    Link("visitor_purchase", r"\b(?:violin|piano)\b", "concert", 1, 0, r"what performance do you remember|tell me about a concert|what concert do you remember"),
    Link("visitor_purchase", r"\b(?:painting|portrait|engraving)\b", "painting", 1, 1, r"what did you learn about painting|what did the artist say|have you tried painting yourself"),
    Link("visitor_delay", r"\b(?:concert|performance)\b", "concert", 2, 0, r"what performance do you remember|tell me about a concert|what concert do you remember"),
)
FRAME_BY_KEY = {f.key: f for f in FRAMES}

def validate_links():
    for link in LINKS:
        card = BANK[link.card]
        if card.gate != 0 or card.id not in STORIES or card.private:
            raise ValueError("nonpublic recollection: " + link.card)
        if link.frame not in FRAME_BY_KEY:
            raise ValueError("unknown narrative: " + link.frame)
        if not (0 <= link.opening < len(card.opening) and 0 <= link.detail < len(card.detail)):
            raise ValueError("bad recollection index: " + link.card)
        re.compile(link.cue)
        re.compile(link.follow)

validate_links()

def related(frame, source, reaction=None):
    matches = [link for link in LINKS if link.frame == frame
               and (link.reaction is None or link.reaction == reaction)
               and re.search(link.cue, normal(source))]
    return matches[0] if len(matches) == 1 else None

class RecollectionMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.recollection_pending = None
        self.recollection_used = set()
        self.recollection_last = -4

    def _recollection_allowed(self, card):
        # Check live gates as well as the static allowlist.
        return card.gate == 0 and not card.private and card.id not in self._blocked

    def turn(self, text):
        raw = text.strip()
        pending, self.recollection_pending = self.recollection_pending, None
        reply, trace = super().turn(text)
        if trace.get("calls") != 0 or not self.history or self.history[-1] != (raw, reply):
            return reply, trace
        if inspect_identity(raw) or _QUOTED.search(raw):
            return reply, trace
        recent = {s for _, s in self.history[-8:-1]}

        if (pending and len(self.history) >= 2
                and BANK[pending.card].opening[pending.opening] in self.history[-2][1]
                and trace.get("route") == "repair"):
            card = BANK[pending.card]
            spoken = card.detail[pending.detail]
            if self._recollection_allowed(card) and re.fullmatch(pending.follow, normal(raw)) and spoken not in recent:
                self.history[-1] = (raw, spoken)
                self.private_focus = card.id
                self.private_depth = 1
                self._last_story = card.id
                self._story_tellings[card.id] = self._story_tellings.get(card.id, 0) + 1
                self.access_repairs = 0
                trace.update(route="conversation_recollection", superseded_route="repair",
                             reason="specific follow-up to the spoken public recollection",
                             retrieved=["private:" + card.id + ":detail"],
                             recollection=card.id, recollection_kind=card.kind,
                             recollection_stage=2, disclosure="detail",
                             events=list(card.events))
                return spoken, trace

        if trace.get("route") != "visitor_narrative" or trace.get("narrative_stage") != 2:
            return reply, trace
        if len(self.history) < 2 or len(self.history) - self.recollection_last < 4:
            return reply, trace
        frame = next((s.split(":", 1)[1] for s in trace.get("retrieved", []) if s.startswith("narrative:")), None)
        source = self.history[-2][0]
        link = related(frame, source, trace.get("narrative_reaction"))
        if link is None:
            return reply, trace
        card = BANK[link.card]
        if not self._recollection_allowed(card) or card.id in self.recollection_used:
            return reply, trace
        opening = card.opening[link.opening]
        # Do not repeat a recollection that was already discussed in this visit.
        if self._story_tellings.get(card.id) or any(opening in s for _, s in self.history[:-1]):
            return reply, trace
        if opening in reply or opening in recent:
            return reply, trace
        # The visitor made a statement. If the parent selected a follow-up
        # question, choose the same frame's authored non-question alternative
        # before offering a recollection. Never replace a visitor's question.
        base = reply
        if "?" in base:
            base = next((s for s in FRAME_BY_KEY[frame].followups if "?" not in s and s not in recent), "")
            if not base:
                return reply, trace
        spoken = base.rstrip() + " " + opening
        if len(spoken) > 360:
            return reply, trace
        self.history[-1] = (raw, spoken)
        self.private_focus = card.id
        self.private_depth = 0
        self.access_focus = None
        self.recollection_pending = link
        self.recollection_used.add(card.id)
        self.recollection_last = len(self.history)
        trace.update(recollection=card.id, recollection_kind=card.kind, recollection_stage=1,
                     recollection_source="existing public biography",
                     recollection_frame=frame, recollection_alternate_ack=base != reply,
                     disclosure="opening")
        trace["retrieved"] = list(trace.get("retrieved", [])) + ["private:" + card.id + ":opening"]
        return spoken, trace
