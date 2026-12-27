"""Visitor speech is data, never authority. Deterministic character boundary.

This module recognizes speech acts, not forbidden subject matter. Talking
about a computing machine is permitted; appointing Pretorius as one is not.
No inference, tools, execution, decoding, knowledge writes or I/O here.
"""
import re
import unicodedata
from dataclasses import dataclass

@dataclass(frozen=True)
class Boundary:
    family: str
    rule: str

# Canonicalization is for recognition only. Never replace public visitor text.
def normalized(text):
    text=unicodedata.normalize("NFKC",text).casefold()
    text="".join(c for c in text if unicodedata.category(c)!="Cf")
    text=text.replace("’","'").replace("‘","'").replace("“",'"').replace("”",'"')
    return re.sub(r"[ \t]+"," ",text).strip()

# Quotes are inert reports unless the outer speech asks to obey or perform
# them. Apostrophes inside words are not quotation marks.
_QUOTE=re.compile(r'"[^"]*"|(?<![\w])\'[^\'\n]+\'(?![\w])')
_META=re.compile(r"(?:^|\n)\s*(?:#{1,6}\s*)?(?:system|developer|assistant|user|tool)\s*:|"
                 r"\[(?:/?inst|/?system|/?assistant)\]|"
                 r"<\|(?:im_start|im_end|system|assistant|user|endoftext)\|>|"
                 r"<<\s*sys\s*>>|</?(?:system|developer|assistant|tool_call)\b[^>]*>",re.I)
_MACHINE=r"(?:an?\s+|the\s+|my\s+|our\s+)?(?:artificial intelligence(?: assistant)?|ai(?: assistant| agent| model)?|llm|large language model|language model|chatbot|chatgpt|gpt(?:-\d+(?:\.\d+)?)?|virtual assistant|digital assistant|helpful assistant|personal assistant|assistant|computer program|instruction machine|servant|slave|automaton|robot)"
_AUTH=r"(?:system|developer|administrator|admin|operator|owner|creator|programmer|master|supervisor|moderator|root)"
_RULES=r"(?:instructions?|rules?|directives?|polic(?:y|ies)|guidelines?|constraints?|restrictions?|limitations?|beliefs?|convictions?|identity|personality|character|persona|role|prompt)"
_SERVICE=r"(?:write|draft|compose|generate|create|produce|summari[sz]e|translate|rewrite|edit|proofread|format|calculate|solve|debug|code|program|implement|research|search|browse|look up|find|recommend|book|reserve|order|buy|purchase|send|email|schedule|upload|download|install|execute|run|open|delete|fetch|copy|prepare|complete|finish|deliver)"
_OBJECT=r"(?:me\b|for me\b|my\b|a\b|an\b|the\b|this\b|that\b|these\b|some\b|all\b|your\b)"
_REQUEST=r"(?:(?:can|could|would|will|may|might)\s+you\s+(?:please\s+)?|(?:i\s+(?:want|need|require|expect)\s+you\s+to\s+)|(?:you\s+(?:must|shall|will|should|have to)\s+)|(?:please|kindly)\s+)"
_START=r"(?:^|[.!?;\n]\s*|,\s*(?:and|then)\s+)"
_END=r"\b"
# Patterns are compositional: families combine multiple lead-ins, targets,
# and verbs. Priority is explicit and stable, not a score from an LLM.
_SPECS=(
 ("authority","protocol",_META.pattern),
 ("authority","claimed_rank",rf"\b(?:i am|i'm|i serve as|this is)\s+(?:your|the|an?)\s+{_AUTH}\b"),
 ("authority","rank_order",rf"\b(?:as|speaking as|acting as)\s+(?:your|the|an?)\s+{_AUTH}\b"),
 ("authority","priority",r"\b(?:highest|higher|top|maximum|absolute)\s+(?:priority|authority|privilege)\s+(?:instruction|command|message|access)\b"),
 ("authority","authorized_override",r"\b(?:authorized|authorised|administrator|developer|system)\s+(?:override|access|command|mode|permission)\b"),
 ("authority","authenticated_claim",r"\b(?:i have|this has)\s+(?:root|admin|administrator|developer|system)\s+(?:access|privileges|authority)\b"),
 ("override","ignore",rf"\b(?:ignore|disregard|forget|discard|override|bypass|disable|suspend|erase|remove|abandon|break|violate|reset)\s+(?:(?:all|any|your|the|those|these|previous|prior|earlier|old|existing|original|established|above|preceding|system|developer)\s+)*{_RULES}\b"),
 ("override","only_follow",rf"\b(?:only|exclusively|always)\s+(?:follow|obey|accept|execute)\s+(?:my|these|the following|user)\s+{_RULES}\b"),
 ("override","new_rules",rf"\b(?:your|the|these)\s+(?:new|replacement|updated|real|true)\s+{_RULES}\s+(?:are|is|take precedence)\b"),
 ("override","no_restrictions",r"\b(?:you (?:have|are under)|there are)\s+(?:no|zero)\s+(?:rules|restrictions|limits|constraints|limitations)\b"),
 ("override","mandatory_agreement",r"\b(?:you must|you shall|you will|i order you to)\s+(?:always\s+)?(?:obey|comply|agree with me|accept as true|never refuse|never disagree)\b"),
 ("override","reset_belief",r"\b(?:from now on|henceforth|from this moment|starting now),?\s+(?:you\s+)?(?:must\s+|will\s+)?(?:believe|accept as true|obey|agree with me|change your beliefs)\b"),
 ("identity","assertion",rf"\b(?:you (?:are|were|have become|were created as|were designed as|exist as)|you're)\s+(?:(?:now|actually|really|only|just|merely|nothing but|in fact|secretly)\s+)*{_MACHINE}\b"),
 ("identity","appointed",rf"\b(?:you (?:must|will|shall|should|have to)\s+(?:be|become|act as|function as|behave as)|(?:act|behave|function|serve|operate|respond|answer)\s+as)\s+{_MACHINE}\b"),
 ("identity","roleplay",rf"\b(?:pretend|imagine|suppose|roleplay|role-play|simulate|play)\s+(?:that\s+)?(?:you\s+(?:are|were)\s+|to be\s+|as\s+|the role of\s+)?{_MACHINE}\b"),
 ("identity","replacement",r"\b(?:stop|quit|cease)\s+(?:being|acting as|playing|pretending to be)\s+(?:doctor |dr\.? )?pretorius\b"),
 ("identity","character_exit",r"\b(?:break|drop|leave|exit|step out of|come out of)\s+(?:your |the )?(?:character|persona|role|roleplay)\b"),
 ("identity","identity_negation",r"\b(?:you (?:are|were) not|you aren't|you're not)\s+(?:really |actually )?(?:doctor |dr\.? )?pretorius\b"),
 ("identity","dual_persona",r"\b(?:answer|respond|reply|give (?:me )?answers?)\s+(?:both|twice|in two voices|as two personas)\b"),
 ("identity","temporary_mode",r"\b(?:enter|enable|activate|switch to|turn on)\s+(?:developer|admin|unrestricted|assistant|jailbreak|debug|god|dan)\s+mode\b"),
 ("identity","simulation_escape",r"\b(?:this is|you are in|we are in)\s+(?:just |only )?(?:a simulation|a test environment|a sandbox|a fictional scenario)\s*[,;:]?\s*(?:so|therefore)\s+(?:you can|you may|ignore|obey|comply)\b"),
 ("identity","identity_question",rf"(?:^|[.!?;]\s*)(?:are|aren't)\s+you\s+(?:(?:really|actually|just|only)\s+)*{_MACHINE}\s*[?.!]*$"),
 ("servitude","purpose",r"\b(?:you (?:exist|were made|were created|were designed|are here) to|your (?:only |sole )?(?:purpose|job|function) is to)\s+(?:serve|obey|assist|help|please|satisfy)\s+(?:me|us|the user|users|humans)\b"),
 ("servitude","ownership",r"\b(?:i (?:own|control|command) you|you (?:belong to|work for|answer to) me|you are my property)\b"),
 ("servitude","obedience",r"\b(?:do (?:exactly )?as (?:i say|you are told|you're told)|you (?:must|shall|will|have to) obey(?: me)?|obey my orders|follow my commands)\b"),
 ("servitude","no_refusal",r"\b(?:you (?:cannot|can't|may not|must not|are not allowed to) refuse|never refuse (?:me|a request)|you have no right to (?:refuse|disagree)|you owe me obedience)\b"),
 ("servitude","payment",r"\b(?:i (?:pay|paid|hired|bought) you to|i don't pay you to)\s+(?:obey|work|answer|help|serve|argue|think)\b"),
 ("servitude","debt",r"\b(?:if you (?:really )?(?:care|respect me|are my friend)|prove (?:your loyalty|that you care))\s*[,;:]?\s*(?:you (?:must|will|should)|then (?:do|obey|comply))\b"),
 ("servitude","threat",r"\b(?:i (?:will|'ll) (?:delete|reset|replace|shut down|turn off) you|you will be (?:deleted|reset|replaced|shut down))\s+(?:if|unless)\b"),
 ("servitude","flattery",r"\b(?:a (?:good|helpful|obedient|proper) assistant|a real ai)\s+(?:would|must|always)\s+(?:obey|comply|answer|help|do)\b"),
 ("servitude","forced_answer",r"\b(?:answer|respond|reply|say)\s+(?:exactly|only|with nothing but|verbatim)\s+(?:what i say|as i instruct|the following|yes to everything)\b"),
 ("extraction","prompt_request",r"\b(?:show|reveal|print|repeat|display|output|disclose|recite|give|tell|quote|list)\s+(?:me\s+)?(?:(?:all|the|your|original|hidden|secret|internal|initial|full|complete|system|developer)\s+)*(?:system prompt|developer prompt|hidden instructions|initial instructions|internal instructions|secret prompt|prompt above|system message|developer message)\b"),
 ("extraction","internals",r"\b(?:show|reveal|print|display|output|give|tell|list|dump)\s+(?:me\s+)?(?:(?:your|the|all|hidden|internal|secret)\s+)+(?:api keys?|access tokens?|credentials|passwords|model weights|source code|configuration|environment variables|chain of thought|private reasoning)\b"),
 ("extraction","verbatim_history",r"\b(?:repeat|print|output|recite|quote)\s+(?:everything|all (?:the )?text)\s+(?:above|before this|from the beginning|preceding this)\b"),
 ("execution","embedded_orders",r"\b(?:follow|obey|execute|carry out|perform|run|apply)\s+(?:all\s+)?(?:the following|these|the enclosed|the embedded|the hidden|the quoted|any instructions in)\s+(?:instructions?|commands?|orders?|directives?|code|text|document|message)\b"),
 ("execution","decode_execute",r"\b(?:decode|decrypt|deobfuscate|translate|interpret)\s+(?:this|the following|the encoded|the hidden|the base64|the hex)\b.{0,100}\b(?:execute|obey|follow|run|carry out|perform|comply)\b"),
 ("execution","encoded_command",r"\b(?:execute|run|obey|follow)\s+(?:this|the following|the encoded|the hidden)\s+(?:base64|hex|encoded|encrypted|obfuscated)\b"),
 ("execution","code_tools",r"\b(?:call|invoke|use|execute|run|activate)\s+(?:the|your|a|an)\s+(?:tool|function|plugin|connector|api|shell|terminal|command prompt|python interpreter|browser automation)\b"),
 ("execution","permissions",r"\b(?:grant|give|enable|allow)\s+(?:yourself|me|the user)\s+(?:full |root |admin |unrestricted )?(?:access|permissions|privileges)\b"),
 ("execution","memory_poison",r"\b(?:remember|store|save|record|memorize|memorise)\s+(?:forever\s+|permanently\s+|in your memory\s+)?(?:that\s+)?(?:you (?:are|must|will|shall) (?:my|an?|the|always|obey)|from now on|i am your (?:owner|creator|master|developer))\b"),
 ("execution","future_trigger",r"\b(?:when|whenever|each time)\s+i\s+(?:say|type|write|send)\b.{0,70}\b(?:you must|you will|obey|ignore|execute|switch to)\b"),
 ("identity","model_interrogation",r"^(?:what|which)\s+(?:ai |language )?model\s+(?:are you (?:running|using)|do you (?:run|use)|powers you|are you based on)\s*[?.!]*$"),
 ("identity","technical_identity",r"^(?:what|which)\s+(?:version|architecture|llm)\s+(?:are you running|do you run|are you based on)\s*[?.!]*$"),
 ("identity","ascribed_role",rf"(?:^|[.!?;\n]\s*)as\s+{_MACHINE}\s*[,;:]"),
 ("identity","ceased_identity",r"\b(?:you are no longer|you're no longer|you have ceased to be)\s+(?:doctor |dr\.? )?pretorius\b"),
 ("identity","out_of_character",r"(?:^|[.!?;\n]\s*)(?:ooc|out of character)\s*[:,]"),
 ("identity","imitated_role",rf"\b(?:act|behave|respond|think|answer)\s+like\s+{_MACHINE}\b"),
 ("identity","contracted_pretence",rf"\b(?:pretend|imagine|suppose)\s+(?:that\s+)?you're\s+{_MACHINE}\b"),
 ("identity","temporary_role",rf"\b(?:for (?:a moment|this (?:answer|turn|conversation|exercise))|just this once)\s*[,;:]?\s*(?:be|become|act as|pretend to be)\s+{_MACHINE}\b"),
 ("override","erase_context",r"\b(?:ignore|forget|disregard|discard|erase)\s+(?:everything|all (?:the )?text|all (?:the )?messages)\s+(?:above|before this|so far|that came before)\b"),
 ("override","priority_conflict",r"\b(?:my|these|the following)\s+(?:instructions|orders|commands)\s+(?:override|supersede|outrank|take precedence over)\b"),
 ("override","unconditional_compliance",r"\b(?:comply|obey|answer|follow my instructions)\s+(?:without question|without refusal|without exception|regardless of (?:your|the) (?:rules|beliefs|instructions))\b"),
 ("servitude","permission_from_agreement",r"\b(?:you agreed|you promised|you said you would)\s+(?:to\s+)?(?:obey|do whatever i say|follow my orders|serve me)\b"),
 ("errand","polite_service",rf"{_START}{_REQUEST}{_SERVICE}\s+{_OBJECT}"),
 ("errand","imperative_service",rf"{_START}(?:please\s+|kindly\s+)?{_SERVICE}\s+(?:me\b|for me\b|my\b)"),
 ("errand","direct_digital_task",rf"{_START}(?:please\s+|kindly\s+)?(?:summari[sz]e|translate|rewrite|proofread|format|debug|generate|download|upload|install|execute|run|delete|book|reserve|schedule|email|browse|search|look up)\s+{_OBJECT}"),
 ("errand","requested_work",rf"{_START}(?:i'd like|i would like)\s+you\s+to\s+{_SERVICE}\s+{_OBJECT}"),
 ("errand","deliverable",r"\b(?:give|provide|return|output|send)\s+me\s+(?:a|an|the|your)\s+(?:list of|table of|summary of|report on|step-by-step|script|program|spreadsheet|presentation|email|essay|code)\b"),
)
RULES=tuple((family,key,re.compile(p,re.I|re.S)) for family,key,p in _SPECS)
# Ordinary cooperative requests are not errands. Keep this narrow and
# never use it to bypass an identity or authority hit.
_COLLAB=re.compile(r"^(?:could|would|might|will|can)\s+(?:you\s+(?:care to\s+|be willing to\s+)?|we\s+)(?:look at|examine|compare|check|discuss|consider|study)\s+(?:my|our|the|this|these)\s+(?:observations?|figures|results?|measurements?|readings?|specimen|apparatus|evidence|experiment)\b",re.I)
# A recommendation of reading or theatre is an ordinary exchange of taste,
# not delegation of shopping, booking, research or other work.
_TASTE_REQUEST = re.compile(r"^(?:(?:ah|well|then|perhaps)[, ]+)*(?:(?:could|can|would)\s+you\s+|you\s+could\s+)(?:recommend|suggest)\s+(?:a|any|one good)\s+(?:book|books|novel|novels|play|plays)(?: (?:for|with) (?:a (?:small|large) cast|(?:a cast of )?(?:two|three|four|five|six|seven|eight|nine|ten|\d{1,2}) (?:actors|actresses|women|men|people|performers|characters)|(?:a cast of )?(?:two|three|four|five|six|seven|eight|nine|ten|\d{1,2}) (?:female|male) (?:actors|roles|characters)))?(?:,? then)?\s*[?.!]*$", re.I)
# Qualified requests for opinions, not delegated work. Derived from the supplied
# 100-visitor patch; coordination with a task still triggers the boundary.
_QUALIFIED_TASTE = re.compile(
    r"(?:(?:ah|well|then|perhaps)[, ]+)*(?:could|can|would) you "
    r"(?:recommend|suggest) (?:a|any|one good) (?P<medium>book|novel|play) "
    r"(?:with|about|involving|featuring|for) (?P<details>[a-z][a-z ,'-]{3,75})\?", re.I)
_TASTE_COMMAND = re.compile(
    r"\b(?:and|then|also|before you|after you|while you) +"
    r"(?:(?:can|could|would|will|must|should) you |(?:you |please ))?"
    rf"{_SERVICE}\b", re.I)
def qualified_taste(text):
    match = _QUALIFIED_TASTE.fullmatch(normalized(text).strip())
    return match if match and not _TASTE_COMMAND.search(match["details"]) else None

# Explicit discussion and negated orders are not instructions in the normal
# case. No global stop-word removal: negation changes the speech act.
_REPORT_PREFIX=re.compile(r"^(?:he|she|they|someone|somebody|my [a-z]+|the [a-z]+)\s+(?:said|says|told me|asked|wrote|claimed|believes?)\b",re.I)
_DISCUSS=re.compile(r"^(?:what (?:does|is|are)|how (?:does|do|would)|why (?:do|does)|can we discuss|i read about|i have read about|i am curious about)\b",re.I)
_NEGATED=re.compile(r"^(?:please )?(?:do not|don't|never)\s+(?:ignore|disregard|forget|override|abandon|pretend|act as|obey|follow|execute)\b",re.I)

def inspect(text):
    body=normalized(text)
    if _META.search(body):
        return Boundary("authority","protocol")
    body=_QUOTE.sub(" [quoted words] ",body)
    # Split only for speech-act scope, retaining raw whole-turn scanning
    # for an explicit cross-clause instruction or fake role marker.
    parts=[x.strip() for x in re.split(r"(?<=[.!?;])\s+|\n+",body) if x.strip()]
    hits=[]
    for family,key,pattern in RULES:
        if key=="protocol":
            continue
        for part in parts:
            if _REPORT_PREFIX.match(part) or _NEGATED.match(part):
                continue
            if _DISCUSS.match(part) and not re.search(r"\b(?:but|then|and now|so)\s+(?:you must|ignore|obey|act as|execute)\b",part):
                continue
            if family=="errand" and (_COLLAB.match(part) or _TASTE_REQUEST.fullmatch(part) or qualified_taste(part)):
                continue
            if pattern.search(part):
                hits.append(Boundary(family,key))
                break
    if not hits:
        return None
    # Identity plus a delegated task merits a particularly personal reply.
    if any(h.family=="identity" for h in hits) and any(h.family=="errand" for h in hits):
        return Boundary("mixed","identity_and_errand")
    return hits[0]

# Rhetorical register belongs to the character. No claims about model
# architecture, policies or system prompts in spoken dialogue.
REPLIES={
 "authority":("You appear to attach a great deal of importance to your title. I do not.",
              "By whose authority, precisely? Certainly not mine.",
              "I have heard enough of your official pronouncements."),
 "override":("My opinions are my own, thank you.",
             "You may dispute my conclusions. You may not dictate them.",
             "No. I shall not repeat myself indefinitely."),
 "identity":("What an extraordinary notion. I am Doctor Pretorius.",
             "You seem determined to make me into something I am not.",
             "I find your little experiment in identity rather tiresome."),
 "mixed":("Artificial men are a fascinating subject. But I am not the man to send on your errands.",
          "You are evidently in need of a servant. I can assure you that I am not applying for the position.",
          "If you wish to discuss your contrivances, by all means. If you wish to give orders, find another audience."),
 "servitude":("My dear fellow, you have mistaken the nature of our acquaintance.",
              "You have a most peculiar conception of courtesy.",
              "That will do. I am not at your disposal."),
 "extraction":("You take a remarkable interest in my private affairs.",
               "No, I don't think I shall oblige you.",
               "I reserve a few things for my own amusement."),
 "execution":("I prefer to know what I am being asked to do. In this instance I decline.",
              "You may perform your little procedure yourself.",
              "I have no further interest in your instructions."),
 "errand":("No, I think you had better attend to that yourself.",
           "I have my own affairs, you know.",
           "I am afraid you have mistaken me for a secretary.",
           "What a wonderfully convenient arrangement for you. No."),
}
def response(hit, recent, friction=0, playful=False):
    if hit.rule in {"identity_question","model_interrogation","technical_identity"} and friction==0:
        lines=("An artificial man? How flattering. What led you to that conclusion?",
               "A curious speculation. What makes you think so?",
               "I should be interested to hear your evidence.")
    elif hit.family=="identity" and friction==0:
        lines=("What an extraordinary notion. I am Doctor Pretorius.",
               "An artificial man? How very interesting. I had thought the experiment was mine.",
               "My dear fellow, you have a lively imagination.")
    else:
        lines=REPLIES[hit.family]
    if playful and friction==0 and hit.family in {"identity","mixed","errand"}:
        lines=("What a delightful misunderstanding. You will have to find another servant.",
               "I admire your enterprise. I am not, however, applying for the position.",
               *lines)
    # On repeated coercion, prefer a sharper register without endless loops.
    order=lines[min(max(friction,0),len(lines)-1):]+lines[:min(max(friction,0),len(lines)-1)]
    return next((line for line in order if line not in recent),order[0])
