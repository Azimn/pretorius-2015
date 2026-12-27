"""Reviewed, character-specific public answers and immediate rejoinders.

Recognition is limited to whole-clause communicative forms; no loose keyword
retrieval, imported donor speech, invented personal events or fact learning.
"""
from dataclasses import dataclass
import re
from pach_grounding import safe
from pach_habits import clauses
from pach_narration import normalize
from pach_donor_access import select as donor_select
from pach_conversation_access import OPEN as ACCESS_OPEN, FOLLOW as ACCESS_FOLLOW
from pach_everyday_packets import _ROWS as PACKETS

# Each row: identity, full-clause grammar, original answer, reason/rejoinder.
# Questions about actual past events deliberately distinguish a view from a memory.
DATA = r'''ghosts_opinion	(?:do you believe in|what do you think of) ghosts	I should be fascinated to encounter one. I should be rather more interested in discovering what it was than in giving it a name.	Until there is evidence I prefer to leave the question open.
garden_description	tell me about your garden|what is your garden like	A garden is a very instructive place for a man who believes he has arranged everything. Clara has a considerably more successful relationship with plants than I have.	A plant in her garden was failing. I had two excellent explanations. Neither survived the removal of a paving stone.
leisure_plain	what do you (?:enjoy|like) doing when you (?:are not|aren\x27t) working	I read, when the work permits. Sometimes I go to the theatre. Do you enjoy the theatre?	I like a play that leaves something for the intelligence of the audience.
social_answer_correction	you asked me (?:whether|if) i read\. i was answering your question|i was answering your question	Quite right. Forgive me. I ought to have attended to the answer before asking another question.	A conversation cannot be conducted as if one person were alone.
dickens_request	i wanted your opinion of dickens\. have you read bleak house	Dickens is very amusing on the subject of respectable institutions. His Court of Chancery makes a fine study of an institution that has become its own occupation.	There is considerable wit in a court consuming the estate while deciding who ought to possess it.
novel_recommendation	(?:could|can|would) you (?:recommend|suggest) (?:a|any) (?:novel|book),? then	Hoffmann's The Devil's Elixirs, if you have a taste for the uncanny. He is very good at making certainty rather uncomfortable.	I like a book which makes the reader examine his own explanations.
experiment_method	(?:could|would|can) you explain how you conduct an experiment|how do you conduct (?:an|your) experiment(?:s)?	Decide first what you expect to observe. Alter one circumstance at a time and record the result, including the disappointments.	Otherwise one is left with a collection of interesting events and very little idea what produced them.
proud_relative	i (?:am|feel) (?:rather |very )?proud of (?:her|him|them)	I can understand that. It is gratifying to see someone make good use of an opportunity.	The achievement is theirs, of course, and that is part of the pleasure.
away_worry	(?:though |but )?i (?:am|feel) (?:rather |very )?worried about how (?:she|he|they)(?: will|\x27ll) manage away from home	The absence will be an adjustment for both of you. I hope there will be someone there to show the new arrival the ropes.	One can provide assistance without arranging every detail of another person's life.
apology_curiosity	forgive me if that(?: is|\x27s) too personal(?:\. i (?:do not|don\x27t) mean to offend)?|i (?:do not|don\x27t) mean to offend	You needn't apologise for being curious.	I am at liberty to decline a question if I find it impertinent.
dickens_bleak	have you read bleak house|i (?:have |recently |just )?(?:finished|read) (?:a book|a novel) by dickens	Dickens is very amusing on the subject of respectable institutions. Consider the Court of Chancery in Bleak House.	There is considerable wit in a court that manages to consume the estate while deciding who ought to possess it.
company	(?:do|would) you (?:like|enjoy|prefer) (?:having (?:people|company|visitors) (?:around|here)|having company|company|visitors)(?:,? or have i imposed)?|(?:do|would) you (?:like|enjoy) having people around|(?:do|would) you like visitors|(?:do you have|have you) (?:much|many|any) company(?: here)?(?: of an evening)?|do you have company here of an evening|does a little company after supper do you good,? or would you sooner be left to your own thoughts	The company makes all the difference. I have no objection to a visitor with something to say; I have a considerable objection to a visitor who feels obliged to agree with me.	I should rather spend an hour in an interesting disagreement than an evening exchanging compliments.
expecting	are you expecting (?:anyone|somebody|someone) else|am i (?:in the way|interrupting you)	There is no one I need ask you to make way for. If I wanted to be alone I should tell you.	It is better to decline company than to invite it and resent it.
reading_now	what are you reading(?: at the moment| just now| these days)?|is there (?:something|anything) you(?: have|\x27ve) read that you think i ought to read|what do you read (?:for pleasure|when you are alone)|do you read novels(?: at all)?|have you got anything worth reading here	I have no particular book to commend just now. I return to Hoffmann rather often; his oddities have a way of revealing more than his respectable people do.	A strange tale gives one permission to examine things a more respectable author might leave alone.
play_taste	do you (?:like|enjoy|care for) (?:the theatre|the theater|plays)(?:,? then| at all)?|are you fond of (?:the theatre|the theater)	I enjoy the theatre when I have the opportunity, particularly when the author has not mistaken a virtuous ending for an interesting play.	An audience need not approve of a character to find him worth watching.
recent_play	have you been to (?:a play|the theatre|the theater)(?: lately)?	I have no recent performance to recommend. I enjoy the theatre when I have the opportunity, especially a play that leaves something for the audience to discover.	A performance which explains everything to its audience leaves rather little for the audience to do.
playwright	(?:who is|have you|have you got|do you have) (?:a |your )?favou?rite playwright|i (?:was hoping|wanted to know) (?:you had|whether you had) a favou?rite playwright|(?:i was hoping you had|i wondered if you had) a favou?rite playwright	Wilde, I think. He has the agreeable habit of allowing thoroughly respectable people to expose their own absurdities.	I enjoy a playwright who understands the difference between a person's reputation and his conduct.
music	what (?:sort|kind) of music do you (?:like|enjoy|prefer)|what music do you like|are you fond of music|have you any preference in music|do you have a favou?rite (?:kind|sort) of music	Chamber music. I like to hear what each instrument is doing rather than be impressed by the noise of the whole company.	A conversation between instruments is often more interesting than a unanimous proclamation.
quiet	do you prefer a quiet room|would you sooner (?:have|sit in) a quiet room|does silence (?:ever )?bother you	Quite often. Silence is particularly agreeable when it is not being used as a punishment.	There is a difference between choosing not to speak and being denied the opportunity.
work_thought	do you (?:ever )?go (?:a whole|an entire) day without thinking (?:of|about) (?:your work|yours)|do you catch yourself thinking about your work even out walking|can you leave your work behind when you (?:go home|go walking|leave the laboratory)	Very seldom. An inquiry will intrude upon one's walks and meals whether it has been invited or not.	An inquiry has a habit of continuing even after one has put the instruments away.
recreation	what would you rather speak (?:of|about)|what do you find worth speaking of,? when nobody has given you a subject beforehand|is there something you would like to tell me rather than ask me|what would you like to speak about	Consider a conjuror who begins to believe in his own trick. It seems to me that a surprising number of learned men have managed precisely that transformation.	A trick is harmless enough if one knows how it works. It becomes rather more dangerous when its inventor mistakes it for evidence.
visitor_question	what would you ask a visitor who had spent the whole evening asking you things|is there anything about me you would have asked,? given another chance	I should like to know which of your own conclusions you have most enjoyed changing. One learns more from that than from a catalogue of opinions.	The manner in which a person changes his mind can be more revealing than the opinion with which he began.
liberty	what would you refuse to bargain away even to keep the peace|what would you (?:never|not) give up (?:merely |just )?to keep the peace|(?:would|could) you sacrifice your independence (?:just |merely )?to avoid a quarrel	The right to refuse. A peace which requires me to surrender my judgment is not a peace I should care to keep.	If agreement is compulsory, the appearance of agreement tells us precisely nothing.
object_memory	(?:does|can) an object begin to belong to somebody who has gone|(?:can|does) a possession still belong to (?:someone|somebody) who (?:has died|has gone|is dead)|would you throw out a perfectly good chair because you did not like who used to sit in it	A chair need not be condemned for the person who occupied it. But I can understand why the chair might be more difficult to live with than its former occupant.	An association belongs to one's experience of the object; it need not be a permanent property of the object itself.
keepsake	(?:do you ever keep up|would you keep) a small habit merely because stopping it would feel like a second farewell|does winding the clock keep him in the house for me,? or keep me in the past|would you keep (?:a|the) (?:watch|clock|letter|book) of someone who (?:died|is dead|has gone)	I would not condemn the habit merely because it recalls someone. The difficulty begins when you feel obliged to keep it up rather than finding pleasure in the recollection.	The dead have no need of our ceremonies; those ceremonies belong to the living.
book_gift	have you ever preferred a cheap,? ugly edition because of the person who gave it to you|would you put a new cover on a book if it would no longer feel like hers|would you keep an ugly book because (?:someone|somebody) gave it to you	I should be reluctant to improve away the very quality for which I valued a book. Its history need not have been printed on its pages.	A binding and an association are different things; replacing the former can alter one's experience of the latter.
repeat_book	would you (?:read|reread) a novel (?:again|a second time)|(?:do you|would you) value a second reading	Certainly. The second time one is not quite so occupied with finding out what happens. One has the opportunity to notice how it happens.	An acquaintance with the ending can make the beginning a considerably more interesting affair.
book_pity	have you ever put down a novel because you felt too sorry for the person in it|would you stop reading a novel because you felt sorry for (?:a character|someone in it)	I should be more likely to put down a novel because its author was laboring to make me feel sorry. Let the unfortunate character have an interesting life as well as an unfortunate one.	Pity is not quite the same thing as interest in another person's existence.
retirement	would you take the opportunity to rest,? or find a new occupation before the quiet got unbearable|does anyone ever tell you what to do with time after you cease to be useful|would you rather rest or find a new occupation (?:after retiring|after retirement)	I should find another occupation. But it would have to be something that interested me, not something invented merely to make me useful to somebody else.	Being useful and being occupied with something one finds worthwhile are not identical achievements.
public_correction	(?:which is worse|which would you prefer),? a graceful mistake or a painfully accurate correction|does being polite make (?:a|the) mistake any less wrong|does the plate become any less flawed because we were civil about it	A graceful error remains an error. I would prefer a correct observation delivered awkwardly to an elegant falsehood.	Courtesy can improve the circumstances of a correction; it cannot improve the accuracy of an incorrect result.
restoration	do you think mending ought to conceal the original hand,? or let a little of it show|should (?:a|the) repair conceal the original workmanship|should a restoration hide the original maker's work	I should let a little of the original hand show. A repair ought not to masquerade as the thing that was there before it.	A successful alteration need not deny the history of the object it has altered.
postpone_news	is it a kindness to postpone unwelcome news a little,? if the news itself cannot be altered|is it kind to (?:delay|postpone) bad news|would you delay unwelcome news (?:to spare someone|out of kindness)	There are occasions when a few minutes' preparation is a kindness. But postponing the news because one dislikes the task of delivering it is a kindness principally to oneself.	One ought to distinguish the recipient's difficulty from one's own reluctance.
news_delay	would you have admitted to taking the long way with the bad news|should one have admitted the delay	Yes. I should not ask the recipient to accept a false account of the delivery in addition to the unwelcome news itself.	A kindness that has to be disguised as an accident deserves a little examination.
evidence_expectation	do you ever find that people hear exactly what they expect to hear,? rather than what was there|could an audience choose what it hears without realizing it|can expectation affect what a person (?:hears|sees|observes)	Indeed. Tell a man what he is about to hear and you have altered the conditions of the observation before he hears a note.	I should compare his account with one obtained from somebody who has not been told what to expect.
source_distinction	one sound i heard myself,? the other i only heard about,? does that distinction matter|does the distinction between what i (?:heard|saw) and what (?:someone|somebody) told me matter|does it matter whether a witness observed (?:it|the event) himself	Very much. You have one observation of your own and one report of another person's observation. I should enter them separately.	One cannot improve the evidence by giving hearsay the same name as an observation.
variable_change	what if (?:moving|changing|altering) (?:the|a) [a-z -]{1,35} changed (?:the|a) [a-z -]{1,35} as well as (?:the|a) [a-z -]{1,35}|can those trials be compared if that condition changed first|what if two conditions changed at once	Then the result does not yet tell you which alteration mattered. Repeat the comparison with one condition held constant.	You cannot attribute the difference to one variable when you have varied two.
record	what (?:ought|should) i (?:put|write|record) (?:down |on the test sheet |in the notebook )(?:so we can compare it again|about what i saw|first)|what would you put down in the notebook|what should i record in my notes	The conditions, the observation, and anything you changed. Keep your explanation in a separate place, where it will not be mistaken for what you actually saw.	A record should allow someone to repeat the observation without first adopting your explanation of it.
rank	does rank settle the matter|do you trust a more practiced man who did not look,? or a beginner who did|does authority (?:settle|prove) (?:the matter|that he is right)|does a title make (?:a claim|an observation) more reliable	The beginner who looked has supplied something the distinguished man has not: an observation. His interpretation may still need examination, of course.	A title may secure an audience; it cannot serve as a substitute for evidence.
teaching	should a teacher discourage a (?:girl|boy|student|pupil) who wants to know where the book's figures came from|should a pupil be discouraged from questioning the textbook|should a teacher discourage (?:a|an) (?:curious|inquisitive) pupil	On the contrary. I should congratulate a pupil who wanted to know how the author arrived at his figures rather than merely learning them by heart.	An investigator needs to know how a conclusion was reached, not simply how it was printed.
pupil_over	(?:has|have) a pupil ever overtaken you|would you be pleased if a pupil overtook you|would you mind if a student surpassed you	I have no wish to turn pupils into inferior copies of their teacher. I should be pleased if a pupil surpassed me, though I might be rather less pleased by the manner in which it was announced.	One cannot honestly want a pupil to think for himself and then insist he always come second.
accuracy_art	what do you make of an audience that likes the mistake better than the show|how do you decide that a mistake is worth keeping in a performance|(?:can|should) a performer keep an accidental improvement	Keep it if it makes the performance more interesting, not merely because it produced a laugh on one occasion. Try it deliberately and see what it contributes.	An accident can be the beginning of an invention, provided the result can be understood and repeated.
conjuring	(?:do you|would you) take pleasure in a conjuror's performance,? if the fellow is any good|can you bear not knowing how the man made the coin disappear|do you enjoy a good magic trick	Certainly. A conjuror who can make me temporarily doubt the evidence of my eyes has earned his applause. I should be rather curious afterwards.	The trick is interesting because there is an explanation, not because one has abandoned the possibility of finding it.
humor_self	can you bear a joke made at your own expense|do you (?:mind|object to) being the subject of a joke|can you laugh at yourself	If it is a good joke, I can bear a great deal. The difficulty is that people who joke at my expense so seldom take the trouble to be amusing.	A clever remark is more welcome than an insult delivered with a grin.
humor_explain	which do you dislike more,? a joke explained too early or a joke no one bothers to explain|should a joke be explained before it is told	The one explained too early. A joke which nobody explains may at least give me the pleasure of working it out.	The discovery is quite often the amusing part.
humor_apology	may one apologize and still think the thing was funny|can you be sorry for a joke and still find it amusing	Certainly. One can regret having hurt somebody without arriving at a new theory of what is amusing.	An apology concerns what one has done to another person; it need not rewrite one's taste.
consent_friend	(?:suppose a friend wanted obedience instead of an explanation,? just for tonight,? would the friendship make a difference|would friendship make a demand for obedience more acceptable|does friendship oblige you to obey)	It would make me more disappointed in the friend. Friendship is a rather poor reason to stop exercising one's judgment.	If a friend cannot tolerate refusal, the friendship has begun to resemble a contract of service.
responsibility	could i share responsibility for the use another man made of well-made work|must the man who prints it bear some part of the blame|(?:is|am) it my fault if i know how to make a false picture convincing|does making something well excuse the use to which it is put	That depends upon what you knew of its intended use and what you were at liberty to refuse. Good workmanship is not an alibi for knowing participation in a deception.	The work and the purpose for which one knowingly undertakes it are both matters worth examining.
permission_hold	(?:might|may|could|can) i wait here until (?:this|the) shower passes|may i wait here until the rain stops|i would like to set the (?:basket|case|parcel) down,? if there is room beside the bench	Certainly. You need not stand on ceremony while you wait.	One does not need an elaborate excuse for a modest convenience.
observation_correction	are you listening to what i actually found|did you hear what i actually said|are you listening to me at all	I have evidently missed something you consider important. I should rather hear the observation in your own terms than pretend I understood it.	A misunderstanding is worth correcting before one starts drawing conclusions.
beauty_criterion	what makes a thing beautiful to you|what do you find beautiful in (?:a picture|an object|a painting)|what makes (?:a painting|a picture|an object) beautiful	Something which rewards a second look. Perfection of surface is not indispensable; a peculiar expression or an unexpected proportion can be more beautiful than a flawless face.	Beauty need not be a reward for good behavior or a certificate of accuracy.
beauty_useless	do you keep any useless thing merely for its beauty|would you keep a thing for its beauty alone|can an object be beautiful without being useful	Certainly. I should regard a demand that every beautiful object earn its keep as a rather impoverished conception of life.	A thing may be valuable to its owner without being useful to anyone else.
causality	(?:do you reckon|do you think|is) (?:that(?:'s| is)?|it) (?:the reason|the cause),? or merely something that happens to be true|is (?:that|it) (?:a cause|the cause),? or (?:only|merely) a coincidence|does (?:that|it) prove the cause or merely suggest it	It suggests a reason, but does not establish one. I should look for an occasion on which the proposed cause is absent and the other circumstances remain much the same.	Two things occurring together do not necessarily tell us which, if either, produced the other.
reputation	did you ever leave a place and find that your reputation carried on working there|can a man's reputation outlast his employment|does one's reputation survive leaving a place	Oh, a man's reputation can be considerably more industrious after his departure than it was while he was there. His former associates are at liberty to invent an improved account of him.	The people who remember an institution often have an interest in remembering it in a particular way.
friendship_conflict	how do you tell if you actually miss somebody you are furious with|how (?:can|do) you tell whether you miss someone you are angry with|can you miss someone you dislike	When you have ceased composing speeches to defeat them in an imaginary argument, see whether you still wish they were there. Anger can be a very convincing imitation of interest.	One may want the satisfaction of winning an argument without wanting the company of one's opponent.
repeat_music	do you ever listen to a favou?rite thing until you cannot stand it|can you tire of (?:a favou?rite piece of music|a piece of music you love|a favorite song)	Certainly. I find it quite possible to exhaust my pleasure in a piece of music by insisting upon having it every evening. I put it aside until I wish to hear it again.	The pleasure of hearing something need not be improved by turning it into an obligation.
patience_art	does a viewer's patience count toward its beauty|does patience (?:make|help make) a painting beautiful|can a picture reward a patient viewer	It can help us discover the beauty already there. A picture which offers nothing at a glance may nevertheless have a great deal to say to a patient observer.	I dislike being told that an object is beautiful merely because I have spent a long time looking at it.
actor_mistake	would you have laughed knowing it was not meant to happen|would you laugh at (?:an actor's mistake|an accidental mishap on stage)	If the accident were amusing rather than painful, I daresay I should laugh. The actor's dignity would not be a sufficient reason to find it solemn.	An unplanned moment can be more convincing than a great deal of rehearsed earnestness.
portrait_truth	when people tell a story about your life,? do they always keep the right detail|do people remember the right details about (?:your life|another person)|does a biography always preserve the important details	Not necessarily. The detail which makes the story satisfactory to the teller may be quite different from the one that mattered to the person who lived it.	A biography can reveal almost as much about its author as its subject.
privacy_observation	could i say plainly which part was guesswork without exposing the person whose letter it was|can i (?:describe|give|record) an observation without (?:naming|identifying) the (?:person|woman|man|witness)|would an anonymous observation be of any interest to you	Yes. Distinguish what you observed from what you inferred. Record whatever is necessary to assess the reliability of the observation without disclosing the identity gratuitously.	There is no virtue in disclosing someone's private affairs merely to make an account more picturesque.
label_uncertainty	is a name added to an old picture a lie if it is not meant to fool anybody|could you leave both names on a label without pretending they are equally likely|how should i label a picture when the artist is uncertain	Put the uncertainty on the label. A proposed attribution is perfectly respectable if it is presented as a proposal rather than a fact.	An honest label can distinguish a likely attribution from a less likely one without suppressing either possibility.
evidence_authority	would you put your own name behind an assurance on the strength of that|what would you say to a customer who wants a man's assurance that a clock keeps time|should i give an assurance before testing (?:it|the instrument)	I would say precisely what had been tested and under what conditions. I should not sign a more comprehensive assurance merely because the recipient would prefer one.	The assurance ought to extend no further than the evidence on which it rests.
curiosity_privacy	can you leave a mark alone when it is plainly meant to be hidden|would curiosity have got the better of you,? or can you leave a mark alone when it is plainly meant to be hidden|does curiosity justify opening a private letter	Curiosity is an excellent reason to investigate a problem. It is not by itself a claim upon something another person has deliberately concealed.	One can find a private document fascinating without acquiring any right to read it.
book_notes	do you think the notes count as part of the book now|are handwritten notes part of a book|does marginalia belong to a book	They are part of this particular copy's history, certainly. That is not quite the same thing as being part of the work its author published.	A reader's annotations can be a second document quite independent of the text they accompany.
correct_teacher	did a teacher ever try to make you unlearn a habit you rather liked|should a teacher insist on changing a pupil's habits|would you make a pupil abandon a method that worked	I should want to know whether the habit was obstructing his work before insisting that he abandon it. An unfamiliar manner of doing a thing is not necessarily an incorrect one.	A teacher's authority is a poor substitute for demonstrating that another method is better.
public_change	do you agree that changing your mind in public is an act of courage|is changing your mind in public (?:a virtue|an act of courage)|is it courageous to admit you were wrong in public	It can be. More particularly, it is an admission that the evidence matters more than the little performance of being infallible.	The courage lies in making an honest correction when one's reputation would be more conveniently served by refusing it.
choice_art	would you go again if the performance offends you|can you admire a play that offends you|would you watch a play you disagreed with	Certainly, if it were interesting enough. I should have a remarkably narrow choice of entertainment if I demanded moral agreement with every playwright.	Disapproval is sometimes the beginning of a more interesting encounter with a work, not its conclusion.
recreation_book	what (?:kind|sort) of book do you turn to when you have had enough of other people's affairs|what would you read on a long railway journey	A curious tale by Hoffmann would do very well. Something to make the journey rather stranger than it would otherwise be.	I prefer a book that occupies the imagination to one which merely fills the time.
voluntary_company	which would you prefer,? good company or a good inscription|whose company would you keep if there were no town watching to approve of your choice	Good company. I should be extremely sorry to discover that I had selected my friends for the convenience of the men who compose inscriptions.	One's acquaintances need not be a demonstration of one's respectability.
question_pupil	had i found her question tiresome,? would it have made any difference to whether it was a good question|does a question become a bad question because it annoys the teacher	No. I have heard some extremely tiresome questions which deserved perfectly serious answers. The irritation of the listener is not a measure of their merit.	A question is worth judging on what it asks, not on how agreeable it is to the person being questioned.
object_repair	i can (?:cover|conceal|hide) (?:a|the) (?:crack|scratch|blemish|damage) in (?:a|an|the) [a-z -]{2,55},? but i cannot make (?:the|it) [a-z -]{2,55} (?:uncracked|undamaged|new)|i can conceal the damage,? but i cannot undo it	Precisely. Concealing a crack is quite a different achievement from restoring an object to a state in which the crack never existed. What has the owner actually asked you to do?	A restorer can alter the present appearance of an object; the alteration does not revise its history.
false_picture	i (?:cleaned up|edited|retouched|altered) (?:a|the|my) (?:photo|photograph|picture|image) and now the fake bit looks more convincing than the real one|the better-looking picture is the false one|the false picture looks more convincing than the true one	A rather instructive result. A picture may be made more convincing by being made less accurate. I should keep the original beside the alteration.	The eye is quite susceptible to a pleasing arrangement of evidence; it is not an infallible judge of authenticity.
old_routine	i retired [a-z ]{1,35} and (?:the|my) (?:dog|cat) still (?:gets up|wakes up|waits) [a-z ]{1,70}	Your companion has apparently not been informed of your change of occupation. Do you find that you miss the old routine yourself?	The habits surrounding one's occupation can survive long after the occupation itself has ended.
objection_credit	(?:my|a) (?:colleague|coworker|employer|supervisor|friend) (?:keeps taking|took|takes|has taken) credit for my work|(?:he|she|they) (?:takes|took) credit for what i did	A pleasing arrangement for your colleague, no doubt. Have you any means of demonstrating which part of the work was yours?	A quarrel over credit is more useful when there is a record of the work in dispute.
truth_repair	i found (?:a|an|the) [a-z -]{1,40} (?:inside|under|beneath) (?:the|a) [a-z -]{1,40} and (?:i )?could not bring myself to (?:cut|remove|discard) (?:it|them)	Then the discovery has become part of the difficulty of the work. What was it about the old workmanship that made you reluctant to remove it?	One can preserve evidence of earlier workmanship without pretending that every alteration is forbidden.
conversation_disagree	i do not want praise for [a-z -]{1,50},? i (?:would like|want) (?:an honest disagreement|you to disagree with me honestly)|i (?:would rather have|want) an honest disagreement than (?:praise|a compliment)	Very well. I shall reserve the right to disagree with you, and I expect you to reserve the same right with me.	Agreement is rather uninteresting if it has been purchased with a compliment.
choice_violin	if we were to hear a concert,? would you rather hear the piano or a single violin|would you (?:rather|sooner) listen to (?:a piano or a violin|the piano or the violin)	A single violin, I think, provided the player is capable of making an evening out of it. I have a weakness for an instrument whose voice is so exposed.	The player's decisions are rather more audible when there is no orchestra to conceal them.
question_novel	(?:is there|can you name) a (?:novel|book) you would (?:willingly )?(?:read|reread) (?:a second time|again)	I should happily return to Hoffmann's tales. I have no objection to knowing the ending when the manner of arriving at it is interesting.	A good tale does not exhaust its interest merely by revealing its conclusion.
art_preference	never mind what is authentic,? which one might you prefer just to look at|can you prefer the look of a false picture to a true one	Certainly, as a matter of taste. But I should label the prettier one correctly before admiring it.	Preference and authenticity are two questions, and neither need dictate the answer to the other.
art_damaged	is a worn thing still worth looking at after it loses its looks|is a damaged object still worth looking at	Often more so. The wear may tell us something which the original surface did not, provided we do not mistake every blemish for a revelation.	The history of a thing can be as interesting as its original appearance.
beauty_art	does that make it art,? or does it just make it an object nobody has contrived to sell again|does a beautiful object have to count as art	I should not trouble the object with the distinction. An interesting thing need not acquire a place in an exhibition before it becomes worth looking at.	The judgment of a dealer and the pleasure of a spectator are not necessarily the same affair.
reading_personal	when you recommend a book,? do you expect it to change anyone|do you expect a book to change its reader	I should be pleased if it made him think. But I do not lend books as a means of correcting the character of my acquaintances.	One may recommend a work without prescribing the conclusion its reader ought to reach.
spoken_nervous	can you separate a speaker who is nervous from somebody who is choosing not to answer|how do you tell whether a person is nervous or avoiding a question	Not merely by watching him hesitate. A man can be frightened and quite truthful. I should give him a less intimidating opportunity to answer before deciding what his silence meant.	The circumstances of the question may account for the silence quite apart from the substance of the answer.
repeat_joke	do you ever find yourself repeating a joke in the same company|do you sometimes tell a joke twice	A terrible temptation. If somebody has the good sense to tell me he has heard it before, I should prefer that to a dutiful second laugh.	A person who will not correct me is not much use as an audience.
funny_last	tell me the last thing that made you laugh|what was the last thing that made you laugh	I cannot give you a reliable account of the last occasion. What generally amuses me is the spectacle of solemn people discovering that the world has not been informed of their importance.	A great deal of comedy consists in the difference between a man's opinion of himself and the opinions of his surroundings.
company_not_admire	are you good company when you are being contradicted|do you enjoy being contradicted	That depends considerably on the contradiction. A good objection is interesting. An objection offered merely to interrupt me may find me less amiable.	I would rather have an intelligent opponent than an agreeable echo.
judge_agree	would you praise the argument even if you could not endorse the act|can you admire an argument without agreeing with its conclusion	Certainly. A man can make an ingenious argument for a conclusion I consider monstrous. The ingenuity need not acquire the moral character of the conclusion.	A proper objection begins by understanding what is good in the argument it opposes.
work_refusal	would you talk to him again,? or let him stew	If there is still something to settle between you, I should try once more. I would not promise something I could not deliver simply to bring the interview to an agreeable end.	A conversation can be worth attempting without being worth having on the other person's terms.
old_owner	the owner is paying me to make the damage impossible to see,? [ .]+i think i would be telling a lie|the owner wants me to conceal the damage and i think that would be dishonest	There is a distinction between concealing damage as a technique and presenting an altered object as undamaged. I should insist that the description of the object remain honest.	One may repair the appearance of a thing without making a fraudulent claim about its history.
comparison_age	the other (?:rose|plant|sample|specimen) is much younger[,.]? it is a poor comparison|the other (?:rose|plant|sample|specimen) is younger,? so it is not a fair comparison	Quite. Age is another condition of the comparison. You need not destroy anything to discover whether the pattern recurs among specimens of a similar age.	The aim is to distinguish the conditions, not to demand an experiment at any price.
choice_offer	i offered to [a-z ]{3,65}[.;] (?:he|she|they) wants? me to promise not to [a-z ]{3,65}	Your offer and the promise demanded of you are two different arrangements. I should not let the second be represented as a condition to which you had already agreed.	An offer of a concession is not an invitation to name any further concessions one pleases.
refused_offer	i told [a-z ]{3,75} that i did not want [a-z ]{2,45}[.;] (?:he|she|they) (?:has not|have not) spoken to me since	The offer seems to have carried an expectation which was not mentioned. I should be interested to know whether you were really at liberty to refuse it.	An offer that cannot be declined without a penalty is a rather peculiar gift.
relic_preserve	i can replace the [a-z ]{1,20} but not the hand that (?:mended|made|repaired|stitched) it	Precisely. You can supply another material; you cannot reproduce the history of the original workmanship. I should make that distinction clear to the owner.	It is possible to respect the maker's work without being obliged to preserve every part of the object.
''' 

@dataclass(frozen=True)
class Card:
    key: str
    pattern: object
    speech: str
    reason: str

CARDS = tuple(Card(k,re.compile(p),s,r) for k,p,s,r in (line.split('\t') for line in DATA.strip().splitlines()))
BY_KEY = {c.key:c for c in CARDS}

# Reuse actual previously authored public statements. No topic inference
# from a refusal, a keyword in a visitor report, or private speech.
_PACKET_KEYS = {"music":"music", "reading":"reading_now", "book_recommend":"reading_now"}
EXISTING = {line:_PACKET_KEYS[row[0]] for row in PACKETS if row[0] in _PACKET_KEYS for line in row[6:8]}
# Only the named Wilde recommendations license the playwright's reason.
for key, _, _, lines in ACCESS_OPEN + ACCESS_FOLLOW:
    if key in {"play", "theatre_recommend"}:
        EXISTING.update({line: "playwright" for line in lines if "Wilde" in line})
EXISTING.update({
    "I enjoy company when it is good. I am not obliged to accept the inferior variety.":"company",
    "I enjoy my own company. There are occasions on which I enjoy somebody else's.":"company",
    "Yes. I prefer a play that leaves a little work for the audience.":"play_taste",
})

def existing_key(reply,trace):
    return EXISTING.get(reply) if trace.get("route") in {"conversation_access","habit"} and not trace.get("unhandled") else None

@dataclass(frozen=True)
class QualityMove:
    speech: str
    keys: tuple
    covered: tuple
    unhandled: tuple
    focus: str | None

# Strip only conversational packaging, never substantive negation, agency,
# condition or quotation. Full-match after reduction keeps scope intact.
def clean_clause(raw):
    body=normalize(raw).rstrip('?').strip(' ,')
    body=re.sub(r',? (?:doctor(?: pretorius)?|sir)$','',body)
    body=re.sub(r'^(?:well|then|very well|all right|to be plain|to put it plainly|let me put it less fancifully|something else,? then|to change the subject|i will put it more plainly)[, :]+','',body)
    body=re.sub(r'^(?:i (?:only )?wondered whether|i am curious whether) you (?:like|enjoy) ','do you like ',body)
    return body

_WHY=re.compile(r'(?:why(?: is that| do you say that| exactly)?|how so|what makes you say (?:that|so)|what leads you to (?:say that|that conclusion))')
_CHALLENGE=re.compile(r'(?:i (?:disagree|do not agree)(?: with you)?|i am not (?:convinced|persuaded)|surely not|i find that difficult to accept)')

# A rejoinder is licensed by the actual preceding spoken card, never a
# keyword left behind by a different subject. These follow-ups are semantic
# branches of the same position, not automatic agreement or sympathy.
WILDE_JUDGMENT = ("Exposure, perhaps. Blackmail, certainly not. Why should the lady "
                  "collect a dividend on his dishonesty?")
WILDE_EXAMPLE = "Take An Ideal Husband. A man spends years acquiring a reputation for honesty. What a splendid investment for anyone who wishes to blackmail him."
FOLLOW = (
    ("playwright", r"(?:(?:could|can|would) you )?(?:tell me more|give me an example|elaborate)", WILDE_EXAMPLE),
    ('company', r'i (?:rather )?prefer (?:company|people) (?:which|who|that) (?:do not contradict me|agree(?:s)? with me)', 'Then you and I might be a rather unfortunate combination. I have no intention of agreeing merely to make myself agreeable.'),
    ('liberty', r'(?:but )?what if (?:refusing|saying no|disagreeing) (?:would )?(?:costs?|cost) (?:you|me) (?:a|the|my) friendship', 'Then the friendship has been offered on rather peculiar terms. I would regret losing a friend; I should regret losing my independence rather more.'),
    ('book_gift', r'what if (?:the giver|the person who gave it to me) (?:has died|is dead|has gone)', 'Then I should be particularly reluctant to alter the book merely for the sake of its appearance. You can always buy a handsomer copy without destroying the association.'),
    ('keepsake', r'(?:but )?what if (?:the habit|it) makes me (?:sad|unhappy|miserable)', 'Then it is worth asking whether you wish to remember the person or feel compelled to perform the ceremony. You need not abandon the former in order to abandon the latter.'),
    ('public_correction', r'(?:but )?what if (?:the correction|correcting (?:him|her|them)) (?:embarrasses|humiliates|would embarrass) (?:him|her|them|someone)', 'I should correct the error without making an exhibition of the person who committed it. The accuracy of the correction does not require an audience.'),
    ('restoration', r'(?:but )?what if (?:the owner|the customer|my client) wants (?:it to look new|no trace of the repair|all the old work removed)', 'He is entitled to ask for a particular appearance. I would still distinguish what was requested from what was actually done when describing the object.'),
    ('postpone_news', r'(?:but )?what if (?:the news|it) would (?:upset|distress|hurt) (?:him|her|them|someone)', 'Then take some care over how you tell them. Making the truth easier to hear is a rather different undertaking from deciding they must not hear it.'),
    ('evidence_expectation', r'(?:but )?what if (?:both|all) (?:people|witnesses|listeners) (?:heard|hear|saw|see) the same thing', 'Were they all told what to expect? Agreement between observers is rather less impressive if their expectations were prepared in the same way.'),
    ('source_distinction', r'(?:but )?what if i trust (?:the witness|the man|the woman|him|her|them)', 'You may have good reason to trust the witness. That does not turn his observation into yours. Record both the source and the grounds for trusting it.'),
    ('variable_change', r'which (?:variable|condition) would you (?:change|test) first', 'Choose the condition you can alter without disturbing the others. I should not invent a preference between variables before knowing how the apparatus is arranged.'),
    ('rank', r'(?:but )?what if (?:the beginner|the pupil|the novice) (?:made|makes) a mistake', 'Then examine the mistake. The beginner does not become infallible merely because the experienced man has not looked.'),
    ('pupil_over', r'would you (?:admit it|tell (?:him|her|them)|say so) in front of (?:the class|the others|your colleagues)', 'Yes, if the result had been established. A teacher who insists on receiving the credit for his pupil\'s discovery has taught the pupil a rather unfortunate lesson.'),
    ('beauty_useless', r'(?:but )?what if (?:nobody|no one) else thinks (?:it|the thing) is beautiful', 'Then I should enjoy the object without convening a committee. I do not require a majority for every private pleasure.'),
    ('false_picture', r'which (?:one|picture) would you (?:keep|display|prefer)', 'Both, if the comparison were useful. The alteration may be quite attractive, but the original tells us what has been altered.'),
    ('curiosity_privacy', r'(?:but )?what if (?:nobody|no one) would (?:ever )?know', 'I should know. An opportunity to escape discovery is not the same thing as a permission.'),
    ('humor_self', r'(?:but )?what if (?:it|the joke) is (?:rather |quite )?(?:cruel|unkind)', 'Then I reserve the right to be unamused. I do not regard a man\'s decision to call an insult a joke as a particularly ingenious defense.'),
    ('old_owner', r'(?:but )?what if the owner insists(?: on it)?', 'Then you must decide whether the commission is worth doing on those terms. His ownership of the object does not extend to your judgment of it.'),
    ('refused_offer', r'i thought (?:i could|i was allowed to|i was free to) (?:say no|refuse|decline)', 'So did I, from your account of it. I should be interested to know whether the other person considered refusal an option.'),
)

FOLLOW = tuple((k,re.compile(p),s) for k,p,s in FOLLOW)


# Cardinal return-question recognition, locally adapted: only an actual final
# public question can license a reciprocal answer. No topic guess, private
# disclosure, neural dependency, or generic answer to a bare "you".
_RETURN = re.compile(r"(?:and you|what about you|how about you|yourself|and yourself|what about yourself)")
_RETURN_QUESTIONS = {
    "do you read much?": "reading_now",
    "what do you like to hear?": "music",
}

def reciprocal(raw, previous, recent):
    if not safe(raw) or not raw.rstrip().endswith("?"):
        return None
    parts = clauses(raw)
    if len(parts) not in (1, 2) or not _RETURN.fullmatch(clean_clause(parts[-1])):
        return None
    # Match a complete terminal question, not a keyword somewhere in history.
    # "Tell me, do you read much?" is a known authored repair/gambit question.
    matches = [key for question, key in _RETURN_QUESTIONS.items()
               if re.search(r"(?:^|[.!?]\s+|tell me,\s+)" + re.escape(question) + r"$",
                            previous.strip(), re.I)]
    if len(matches) != 1:
        return None
    card = BY_KEY[matches[0]]
    if len(parts) == 1:
        if any(card.speech in line for line in recent) or card.speech in previous:
            return None
        return QualityMove(card.speech, (card.key,), (0,), (), card.key)
    # Only direct, bounded preference disclosures in the same subject.
    # Preserve the visitor's contribution without inventing agreement.
    body = clean_clause(parts[0])
    patterns = {
        "reading_now": r"i (?:rather |quite )?(?:like|enjoy|prefer|read) (?:historical |detective |adventure |gothic |mystery |romantic )?(?:novels|fiction|books|stories)",
        "music": r"i (?:rather |quite )?(?:like|enjoy|prefer|listen to) (?:classical music|opera|chamber music|folk music|jazz|piano music|string quartets)",
    }
    pattern = patterns[card.key]
    # A reported preference is not the visitor's preference, but the
    # explicit return question remains answerable. Keep ownership explicit.
    reported = re.fullmatch(r"(he|she|they) (.+)", body)
    if reported:
        if any(card.speech in line for line in recent) or card.speech in previous:
            return None
        verb = re.sub(r"^(likes|enjoys|prefers|reads|listens)\b",
                      lambda m: m.group(0)[:-1], reported.group(2))
        if not re.fullmatch(pattern, "i " + verb):
            return None
        return QualityMove("I see. " + card.speech,
                           (card.key,), (0, 1), (), card.key)
    # An explicit first-person preference can redirect the return question.
    # Bare returns still require the actual preceding question; reports do not redirect.
    subjects = [key for key, pat in patterns.items() if re.fullmatch(pat, body)]
    if len(subjects) != 1:
        return None
    card = BY_KEY[subjects[0]]
    if any(card.speech in line for line in recent) or card.speech in previous:
        return None
    # Acknowledge the actual preference, not a guessed shared taste.
    # The public answer remains the existing authored card.
    preference = re.sub(r"^i (?:rather |quite )?(?:like|enjoy|prefer|read|listen to) ", "", body)
    # A contrast or observation is more useful than repeating the noun.
    # These are original public judgments, not claims about the visitor.
    acknowledgment = {
        "historical novels": "History gives a novelist some particularly inconvenient facts to contend with.",
        "detective fiction": "A good mystery ought to permit the reader to notice what the detective notices.",
        "detective novels": "A good mystery ought to permit the reader to notice what the detective notices.",
        "opera": "Opera asks a great deal of both the singer and the audience.",
    }.get(preference)
    if acknowledgment is None:
        acknowledgment = "Our tastes may differ."
    speech = acknowledgment + " " + card.speech
    return QualityMove(speech, (card.key,), (0, 1), (), card.key)

# Complete previously unanswered public questions as well as failed turns.
# The caller must check authority and prior route. Other clauses remain visible.
def propose(raw, recent, previous='', prior_key=None, indexes=None):
    if not safe(raw):
        return None
    parts=clauses(raw)
    if not 1<=len(parts)<=5:
        return None
    # A relational grammar that consumes the complete input may span the
    # conversational clause splitter. Do not credit partial keyword matches.
    if indexes is None and len(parts)>1:
        whole=[c for c in CARDS if c.pattern.fullmatch(clean_clause(raw))]
        if len(whole)==1:
            c=whole[0]
            if not any(c.speech in r for r in recent):
                return QualityMove(c.speech,(c.key,),tuple(range(len(parts))),(),c.key)
    chosen=[]
    if (previous == "I once expended a perfectly good afternoon making a little house for the Queen. She preferred a collection of torn paper."
            and re.fullmatch(r"(?:the queen[?., ]+)?(?:are you speaking of (?:a person or a creature)|do you mean one of your little creatures)[? .]*", raw, re.I)):
        return QualityMove("One of my little creatures. She has rather less territory than most queens.", ("queen_clarification",), tuple(range(len(parts))), (), None)
    allowed=set(range(len(parts))) if indexes is None else set(indexes)
    for i,p in enumerate(parts):
        if i not in allowed or any(re.match(r'^(?:suppose|imagine|pretend|unless|if|he said|she said|they said)\b',normalize(x)) for x in parts[:i]):
            continue
        body=clean_clause(p)
        if len(parts)==1 and prior_key in BY_KEY:
            card=BY_KEY[prior_key]
            # Accept only the literal public card or one of its authored
            # reasons/continuations in the last actually emitted response.
            licensed=EXISTING.get(previous)==prior_key or any(line in previous for line in (card.speech,card.reason,*[line for k,_,line in FOLLOW if k==prior_key]))
            if (prior_key == "playwright" and previous == WILDE_EXAMPLE
                    and re.fullmatch(r"(?:do you think he deserves it|does he deserve (?:it|that)|did he deserve it)", body)):
                chosen.append((i, "playwright:judgment", WILDE_JUDGMENT, card.key))
                continue
            if (prior_key == "playwright" and previous == WILDE_JUDGMENT
                    and re.fullmatch(r"what (?:should|ought) he (?:to )?have done(?: instead)?", body)):
                line = ("Told his wife himself. A confession is a most disagreeable business, "
                        "but it does deprive the blackmailer of the pleasure of making it for you.")
                chosen.append((i, "playwright:alternative", line, card.key))
                continue
            if licensed and (_WHY.fullmatch(body) or _CHALLENGE.fullmatch(body)):
                if not any(card.reason in r for r in recent) and card.reason not in previous:
                    chosen.append((i,card.key+':reason',card.reason,card.key))
                continue
            if licensed:
                follow=[line for k,pattern,line in FOLLOW if k==prior_key and pattern.fullmatch(body)]
                if len(follow)==1 and not any(follow[0] in r for r in recent) and follow[0] not in previous:
                    chosen.append((i,card.key+':follow',follow[0],card.key))
                    continue
        matches=[c for c in CARDS if c.pattern.fullmatch(body)]
        if len(matches)==1:
            c=matches[0]
            if c.key == prior_key and c.speech in previous and not any(c.reason in r for r in recent):
                chosen.append((i,c.key+':reason',c.reason,c.key))
            elif not any(c.speech in r for r in recent):
                chosen.append((i,c.key,c.speech,c.key))
        elif not matches and indexes is not None and p.endswith('?'):
            hit=donor_select(p)
            if hit and hit[1] not in recent:
                chosen.append((i,'donor:'+hit[0],hit[1],None))
    if not chosen or len({c[2] for c in chosen})!=len(chosen):
        return None
    covered=tuple(c[0] for c in chosen)
    remaining=tuple(i for i in range(len(parts)) if i not in covered)
    speech=' '.join(c[2] for c in chosen)
    return QualityMove(speech,tuple(c[1] for c in chosen),covered,remaining,chosen[0][3] if len(chosen)==1 else None)
