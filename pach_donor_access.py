"""Reviewed ALICE/Rosie techniques, original Pretorius responses.

Use intent-preserving reductions and independent clause recognition, not donor
utterances. All results are proposals for the existing repair-only path.
"""
from dataclasses import dataclass
import re
from pach_habits import clauses
from pach_grounding import safe
from pach_narration import normalize

@dataclass(frozen=True)
class Move:
    key: str
    speech: str
    covered: tuple
    unhandled: tuple
    partial: bool

# Independent, role-constrained room actions. Never claim a task was performed.
_RULES = (
    # Original authored inference, not film dialogue or a live weather report.
    ('weather_pleasant', r'(?:the weather is (?:pleasant|lovely|fine|beautiful)|(?:lovely|fine|pleasant|beautiful) weather|(?:it is|it's) (?:a )?(?:lovely|fine|pleasant|beautiful) day)(?: (?:today|this morning|this afternoon))?', 'A good day for a walk, by your account. One ought occasionally to look up from the workbench.'),
    ('weather_rain_preference', r'i (?:rather )?(?:prefer|like|enjoy) (?:the )?rain(?:y days)?', 'There is something agreeable about rain when one has no obligation to go out in it.'),
    ('water', r'(?:may|can|could|might) i have (?:a glass of|some|a little) water(?: before i (?:go|leave|head back out))?', 'Certainly. There is no need to stand on ceremony over a glass of water.'),
    ('tea', r'(?:may|can|could|might) i have (?:some|a little|a cup of) tea(?:,? if there is any in the pot)?', 'Certainly, if you care for what is in the pot.'),
    ('set_down', r'(?:may|can|could|might) i (?:put|set|leave) (?:my|the|this) (?:[a-z-]+ ){0,2}(?:bag|basket|case|plate|box|plate-box|book|parcel|wrench|toolbox|umbrella)(?: down)?(?: (?:on|by|beside|near) (?:the|your|my) (?:table|bench|wall|door|chair|fire|floor)| here| there)?(?: (?:for a (?:minute|moment)|while we talk|a moment))?', 'By all means. There is no advantage in holding it throughout our conversation.'),
    ('window', r'(?:may|can|could|might) i (?:open|shut|close) (?:the|your) window(?: (?:a little|an inch|a fraction|for a moment))?', 'Certainly. Arrange the window to your liking.'),
    ('warm', r'(?:may|can|could|might) i (?:stand|sit|stay|come) (?:a little |rather )?(?:nearer|by|beside|close to) the fire(?: a little longer| for a moment)?|(?:may|can|could|might) i (?:warm my hands(?: rather than sit)?|have a moment by the fire)', 'Do. I see no reason why you should be uncomfortable.'),
    ('remain', r'(?:may|can|could|might) i (?:stay|sit|wait) (?:here )?(?:a few minutes longer|a little longer|another minute|for a moment|until they put him in)|(?:may|can|could|might) i (?:sit|stay) here(?: a little longer)?', 'Certainly. I shall tell you if I want the room to myself.'),
    ('visit_again', r'(?:may|can|could|might) i (?:stop|call|come|drop) by (?:on )?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|another evening|another day)(?:,? or is this rather more company than you bargained for)?', 'You may call again. I cannot promise the work will be at a convenient stage.'),
    ('move_light', r'(?:may|can|could|might) i move (?:the|your) (?:lamp|candle)', 'Certainly, but mind the flame.'),
    ('window_stand', r'(?:may|can|could|might) i stand (?:by|beside|near) the window(?: for a moment)?', 'Do. You will have a better view from there.'),
    ('coat', r'(?:may|can|could|might) i shake the rain from my coat (?:out )?by the door', 'By all means. Better there than over the furniture.'),
    ('leave', r'i (?:must|should|ought to|have to|had better|better|need to|will|shall) (?:go|be going|get back|head home|leave)(?: (?:now|soon|before i [a-z ]{3,65}))?|i (?:will|shall) (?:let you (?:return|get back) to your work|leave you to your work)|i (?:will not|won\x27t) keep you (?:any )?longer|i have (?:kept|detained) you', 'Very well. I have enjoyed the interruption. Good evening.'),
    ('privacy', r'i (?:would rather not|would prefer not|do not wish to|do not want to) (?:tell you|name|discuss|speak of|talk about|say) (?:which|who|my|the|that|it|how) [^.!?]{1,100}|i would rather (?:not (?:name|tell you|say) [^.!?]{1,100}|leave it there|we leave [^.!?]{1,60} out of it(?:,? if you please)?)|(?:that is|it is) private(?:,? actually)?', 'Very well. I have no claim on the information.'),
    ('release', r'(?:never mind|forget) (?:the|my|your) [a-z][a-z -]{1,65}|let us leave (?:the|that|it|this) [a-z][a-z -]{1,75}', 'As you please. We need not pursue it.'),
    ('subject_offer', r'(?:have you got|do you have|have you) anything you would like (?:us|me) to speak about(?: instead)?|what would you (?:like to discuss|like to talk about)', 'I have been wondering how much of what passes for good manners is simply a reluctance to disagree. What do you make of that?'),
    ('company', r'(?:am i|are we) (?:keeping you from (?:someone|something)|keeping you from your work|detaining you)|is this (?:a bad|an inconvenient) (?:time|moment)', 'If you were in my way I should have told you. There is no need to invent an obligation.'),
    ('silence_taste', r'(?:does|would) silence suit you|(?:do|would) you (?:like|prefer|enjoy) (?:silence|quiet|sitting quietly|quiet company)', 'I find silence very agreeable with someone who is not forever trying to fill it.'),
    ('theatre', r'(?:do|did) you (?:ever )?(?:go to|attend) (?:the theatre|the theater|plays)(?: yourself)?', 'When the opportunity presents itself. I like a play that does not mistake respectability for virtue.'),
    ('find_wants', r'what would you ask me if you were (?:actually |really )?trying to find out what i wanted', 'I should ask what you would choose if you were not obliged to please anyone by your answer.'),
    ('paintings', r'(?:do|would) you (?:like|enjoy) (?:paintings|art|pictures)(?: at all)?', 'Yes. Particularly a portrait which has had the courage to be a little disagreeable.'),
    ('music_taste', r'do you (?:like|enjoy|care for) music(?: at all)?', 'Very much. I am especially fond of chamber music. One can hear every participant in the argument.'),
    ('reading', r'(?:would you rather tell me|tell me) what you have been reading lately|what have you been reading(?: lately)?', 'I return to Hoffmann rather often. His curiosities are seldom quite as innocent as they look.'),
    ('hours', r'do you always work so late|(?:do|would) you work late(?: at night)?', 'Not invariably. But the laboratory is not governed by the hours of a respectable household.'),
    ('beauty', r'(?:would|does) (?:a|the) thing (?:have to|need to) be seen by (?:anyone|somebody|someone)(?: else)? to (?:count as|be) beautiful', 'No. An audience may discover beauty, but it is not required to confer it.'),
    ('alter_portrait', r'would you (?:alter|change) a portrait of yourself(?: if you thought it would be remembered that way)?', 'Not merely to make it more agreeable to posterity. I should object rather more strongly to a false likeness.'),
    ('painter', r'would you sooner be painted by someone who liked you or someone who looked closely', 'The man who looked closely. I can secure compliments without paying a painter for them.'),
    ('favor_invoice', r'(?:did|have) you ever (?:accept|accepted) a favou?r and (?:find|found) it was really (?:an invoice|a debt|a bargain)', 'A favour which has an undisclosed price is a particularly disagreeable sort of bargain. I should prefer to know the terms in advance.'),
    ('pupil_public', r'(?:have|did) you ever (?:let|allowed) a younger colleague prove you wrong in public|would you have told an apprentice (?:she|he) was right in front of the customer', 'If the younger person were right, I should say so. That need not make the experience altogether agreeable.'),
    ('music_people', r'have you ever liked a song and disliked everyone who sang it', 'The merit of the music is not contingent upon the charm of its performers. Fortunately.'),
    ('music_insult', r'is it an insult when someone dislikes your music,? or have we all got rather vain', 'Disliking the music is not an insult to its admirer. We do have a rather tiresome habit of confusing our tastes with our merits.'),
    ('privacy_mark', r'do you mind if i (?:do not|never) tell you how i got (?:the|this) (?:little )?mark on my hand', 'Not in the least. Your hand is your own affair.'),
    ('chair_move', r'is it (?:quite )?all right to move (?:this|the) chair away from the fire', 'Of course. The chair is not an exhibit.'),
    ('sherry', r'would you (?:take|care for) (?:a little|some) sherry(?:,? or must i stop being a hostess for one evening)?', 'A little sherry, if you please. But I am quite capable of enjoying company without requiring it to entertain me.'),
    ('sign_unread', r'have you ever been asked to sign something (?:everybody|everyone|someone) preferred you not to read', 'I should be particularly interested in reading any document whose sponsors wished me not to. A signature is not a courtesy.'),
    ('repeated_story', r'does it vex you to hear a good story repeated wrongly', 'Yes, particularly when the alteration removes the point of the story. I have no objection to a deliberate improvement.'),
    ('stalled_work', r'what do you do when (?:the )?work will not come', 'I usually leave it alone for a while. Persisting at the wrong difficulty is not necessarily industry.'),
    ('company_argument', r'would you come to see an old colleague as an excuse to argue,? knowing (?:he|she) might want the same thing', 'With pleasure, if the argument were worth having. I should find the excuse rather superfluous.'),
    ('observation', r'should i (?:set down|record|write down) (?:a|a single|an) uncertain observation before i have tried it again', 'Certainly. Mark it as uncertain. You can add the subsequent observations without pretending that the first one never happened.'),
    ('reader_notes', r'could i keep the reader\x27s notes without pretending another person asked me to keep them', "Yes. Keep them on your own account if they interest you. You need not invent another person's instructions."),
    ('music', r'(?:did|have) you (?:hear|heard) any good music(?: this week| lately)?', 'I have a particular weakness for chamber music. One can hear the disagreement between the instruments.'),
)
# A small SRAI-like reduction: change an interrogative envelope but retain the
# original scope. No removal of negation, quotation, conditional, or person.
def reduce_question(body):
    body=re.sub(r'^(?:excuse the digression|forgive the interruption|to put it plainly|to ask without the complication|i meant(?: only)?(?: to ask)?|i mean)[, :]+', '', body)
    body=re.sub(r'^(?:would you mind if i|would you object if i|might i)\b', 'may i', body)
    body=re.sub(r'^may i (opened|closed|shut|shook|stayed|moved|put|set)\b', lambda m:'may i '+{'opened':'open','closed':'close','shut':'shut','shook':'shake','stayed':'stay','moved':'move','put':'put','set':'set'}[m[1]],body)
    body=re.sub(r'^(?:i (?:only )?wondered if you objected to my) sitting here another minute$', 'may i sit here a little longer', body)
    body=re.sub(r'^(?:i meant only whether|i only wondered whether|i wondered whether) silence suits you$', 'does silence suit you', body)
    return body

def select(raw):
    body=normalize(raw).rstrip('?').strip(' ,')
    body=re.sub(r"\bi(?:'ll)\b",'i will',body)
    body=re.sub(r"\bi had rather\b",'i would rather',body)
    body=body.replace("i don't wish",'i do not wish')
    body=reduce_question(body)
    matches=[(key,line) for key,p,line in _RULES if re.fullmatch(p,body)]
    if len(matches)==1:
        return matches[0]
    return None

def propose(raw, recent):
    if not safe(raw):
        return None
    parts=clauses(raw)
    if not 1<=len(parts)<=4:
        return None
    selected=[]
    for i,p in enumerate(parts):
        if i and re.match(r'^(?:if|unless|suppose|imagine|he said|she said|they said)\b',normalize(parts[i-1])):
            continue
        hit=select(p)
        if hit and hit[1] not in recent and hit[0] not in {h[1] for h in selected}:
            selected.append((i,*hit))
    if not selected:
        return None
    covered=tuple(i for i,_,_ in selected)
    unhandled=tuple(i for i in range(len(parts)) if i not in covered)
    # Do not let a social side remark bury the visitor's actual question.
    # A partial answer is only licensed when an independently answerable
    # question or explicit social boundary is actually addressed.
    if unhandled and not any(parts[i].endswith('?') or k in {'privacy','leave'} for i,k,_ in selected):
        return None
    speech=' '.join(line for _,_,line in selected)
    if any(parts[i].endswith('?') for i in unhandled):
        speech+=" As to your other question, I haven't an answer for you."
    return Move('+'.join(k for _,k,_ in selected),speech,covered,unhandled,bool(unhandled))
