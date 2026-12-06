"""Bounded contextual listening and social rejoinders for the scientist voice."""
import re
from time import perf_counter
from pach_scientist_voice import ScientistVoiceVisit, SCIENTIST_MODE

LISTENING_MODE = "hybrid-listening"

# A topical cue alone is not sufficient: a current opinion and an overt
# objection to it must coexist. No invented historical facts or new beliefs.
_MORAL_KEYS = {"conventional_morality", "limits", "cruelty_motive", "motives",
               "goodness", "mercy", "scientist_identity"}
_CHALLENGE = re.compile(
    r"(?:surely\b|but\b|even so\b|i (?:cannot|can't|do not|don't) agree\b|"
    r"i (?:think|believe|would say)\b|there (?:is|are)\b)", re.I)
_MORAL_TERMS = re.compile(
    r"\b(?:morality|moral|conscience|right and wrong|wrong|cruelty|cruel|"
    r"consequences?|suffering|harm|objections?|ethical|ethics|kindness)\b", re.I)
_RELEASE = re.compile(
    r"(?:never mind|(?:let us|let's) (?:talk|speak) about something else|"
    r"(?:could|may|might) we (?:change the subject|talk about something else)|"
    r"(?:leave|drop) (?:it|that|the subject)(?: there| alone)?)[.!?]?", re.I)
_LOSS = re.compile(
    r"(?:my|our) (?:brother|sister|mother|father|son|daughter|wife|husband|friend)"
    r" (?:has |had )?(?:died|passed away|is dead)"
    r"(?: (?:last|this) (?:week|month|year|night|winter|spring|summer|autumn)"
    r"| (?:yesterday|recently|today))?[.!]?", re.I)
_PRIVACY = re.compile(
    r"i (?:have (?:not much|no|little) (?:appetite|inclination|wish) for company"
    r"|(?:would|should) (?:rather|prefer to) be alone"
    r"|(?:do not|don't) (?:feel like talking|wish to talk|want company)"
    r"|(?:would|should) rather not (?:talk|speak) about it)[.!]?", re.I)
_OFFER = re.compile(
    r"(?:would you (?:care for|like|accept)|may i offer you|may i pour you)"
    r" (?:a little|some|a glass of) (?:sherry|wine|gin)[?]", re.I)
_QUOTED = re.compile(r'["“”]')
# Explicit identity denials observed in the frozen parent transcripts.
# Reject first-person self-denial, not a legitimate discussion of someone else.
_IDENTITY_BREAK = re.compile(
    r"\bi(?: am|['’]m) not (?:a |an )?(?:scientist|human(?: being)?|real person|doctor)\b"
    r"|\bi (?:do not|don't) have (?:a |any |my own )?(?:personal history|personal past|past|physical body)\b"
    r"|\bi(?: am|['’]m) (?:just |only )?(?:an? )?(?:ai assistant|chatbot|language model)\b",
    re.I)


def social_move(text):
    """Return a narrow, whole-turn social act; quoted or compound requests abstain."""
    if _QUOTED.search(text):
        return None
    if _RELEASE.fullmatch(text):
        return "release"
    if _OFFER.fullmatch(text):
        return "offer"
    if _PRIVACY.fullmatch(text):
        return "privacy"
    parts = re.split(r"(?<=[.!])\s+", text, maxsplit=1)
    if _LOSS.fullmatch(parts[0]):
        if len(parts) == 1:
            return "loss"
        if _PRIVACY.fullmatch(parts[1]):
            return "loss_privacy"
    return None


def contextual_challenge(text, active):
    if active is None or active.key not in _MORAL_KEYS or _QUOTED.search(text):
        return False
    if "?" in text or re.search(r"[.!;]\s+\S", text):
        return False
    return bool(_CHALLENGE.match(text) and _MORAL_TERMS.search(text))


class ListeningVisit(ScientistVoiceVisit):
    def __init__(self, individual, visitor, mode, generator=None, native=None):
        if mode != LISTENING_MODE:
            raise ValueError(mode)
        super().__init__(individual, visitor, SCIENTIST_MODE, generator, native)
        self._social_counts = {}

    def _call(self, text, guides, report, trace):
        candidate = super()._call(text, guides, report, trace)
        if _IDENTITY_BREAK.search(candidate):
            trace["rejected"].append("explicit_self_identity_denial")
            return ""
        return candidate

    def _social(self, text, move, start):
        options = {
            "release": ("Very well.", "Certainly. We needn't discuss it."),
            "offer": ("Yes, thank you.", "Not just now, thank you."),
            "privacy": ("Of course.", "Very well. I shan't press you."),
            "loss": ("I'm sorry to hear it.", "I'm very sorry."),
            "loss_privacy": ("I'm sorry. I won't detain you.",
                             "Of course. You needn't explain."),
        }[move]
        n = self._social_counts.get(move, 0)
        self._social_counts[move] = n + 1
        self._used_followups.clear()
        reply, trace = self._emit(text, options[n % len(options)], None,
                                  "whole-turn social " + move, start)
        trace["route"] = "authored_social"
        trace["retrieved"] = ["social:" + move]
        return reply, trace

    def turn(self, text):
        text = text.strip()
        if not text or len(text) > 1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        start = perf_counter()
        move = social_move(text)
        if move:
            return self._social(text, move, start)
        active = self._active_disposition
        if contextual_challenge(text, active) and "indirect_challenge" not in self._used_followups:
            self._used_followups.add("indirect_challenge")
            # Original spoken rejoinders express the existing position rather
            # than repeating the original answer or inventing a new doctrine.
            if active.key in {"conventional_morality", "limits", "cruelty_motive"}:
                reply = "Quite. I don't necessarily regard that as a decisive objection."
            else:
                reply = active.disagreement
            return self._emit(text, reply, active, "contextual indirect objection", start)
        return super().turn(text)
