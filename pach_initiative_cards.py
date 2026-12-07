"""Optional, bounded initiative: a spoken observation offers a real branch.

Each card is keyed to a specific successful access rule. Followups depend on
the invitation actually spoken, not generic topic words. Original dialogue,
not quotations or newly established autobiographical facts.
"""
import re

CARDS = [
  [
    "life_purpose",
    "science_purpose",
    "life",
    "There is one distinction in particular that fascinates me.",
    "what distinction|which distinction|what is that distinction",
    "The distinction between producing movement and producing something that continues to live. A clockmaker can accomplish the former remarkably well.",
    "and the latter|what about the latter|how is the latter different",
    "The latter must sustain itself when its maker ceases to attend to it. That is a rather less accommodating proposition."
  ],
  [
    "life_growth",
    "life_growth",
    "life",
    "A crystal is an excellent nuisance to a simple definition of life.",
    "why is it a nuisance|why a crystal|what do you mean by that",
    "It possesses one of the properties we habitually associate with living things without possessing the rest. An inconvenient example is often more valuable than a convenient one.",
    "what other examples|another example|can you think of another example",
    "Consider a seed in winter. Its lack of visible activity does not establish that it is dead."
  ],
  [
    "life_origin",
    "life_origin",
    "life",
    "There is a certain arrogance in declaring the question settled.",
    "whose arrogance|what do you mean by arrogance|why arrogant",
    "One sometimes encounters a gentleman who substitutes an elegant description of the problem for an explanation of it.",
    "how would you tell the difference|how can you tell the difference",
    "Ask what observation the explanation permits you to predict that you could not otherwise have predicted."
  ],
  [
    "life_proof",
    "life_proof",
    "life",
    "I would be particularly interested in what the specimen does when nobody is attending to it.",
    "why when nobody is watching|why is that interesting|why unattended",
    "Because a creature that does nothing except respond to its maker tells us rather little about its own requirements or inclinations.",
    "what would you look for|what would it do",
    "Whether it seeks favourable conditions, maintains itself, and persists in its activities without a fresh command."
  ],
  [
    "life_failure",
    "life_failure",
    "life",
    "A notebook is a rather unforgiving companion on such occasions.",
    "why a notebook|why unforgiving|what would you record",
    "It preserves the discrepancy between what one hoped to observe and what one actually observed, provided one has the honesty to write it down.",
    "would you repeat the experiment|would you try again",
    "Only if I had a reason to think the next trial would illuminate something the first had not."
  ],
  [
    "life_beauty",
    "life_beauty",
    "life",
    "The fascination of appearances is an old theatrical trick.",
    "what theatrical trick|how is it theatrical|what do you mean by theatrical",
    "Give the audience the outline of something familiar and it supplies the missing particulars for itself. I should not care to let that happen in an experiment.",
    "how would you avoid that|how do you prevent that",
    "Describe what the specimen actually does before deciding what it resembles."
  ],
  [
    "literary_ghosts",
    "books_ghosts",
    "books",
    "The most agreeable ghosts need not even appear.",
    "how so|how can that be|what do you mean by that",
    "An unexplained footstep can be much more effective than an apparition described in exhaustive detail. The reader supplies a good deal of the terror.",
    "why is that more effective|why is it frightening",
    "Because uncertainty leaves the imagination some employment. A detailed explanation deprives it of that opportunity."
  ],
  [
    "literary_truth",
    "books_fiction_truth",
    "books",
    "There is something rather revealing about an invented conversation.",
    "what is revealing about it|how is it revealing|what do you mean by that",
    "The novelist has to decide what his people notice, what they conceal and what they misunderstand. He cannot make them interesting merely by giving them an occupation.",
    "what makes a character interesting|what would make one interesting",
    "A purpose of his own, among other things. One grows tired of people who exist entirely for the convenience of the principal character."
  ],
  [
    "literary_bad",
    "books_bad_writer",
    "books",
    "I have much the same objection to a bad scientific paper.",
    "in what way|why a scientific paper|what objection",
    "Its observations are made to march rather too neatly towards a conclusion the author had already decided upon.",
    "what should the author do instead|what would you prefer",
    "Leave sufficient detail for the reader to reach an inconvenient conclusion of his own."
  ],
  [
    "science_criticism",
    "science_peer",
    "science",
    "There is an art to being contradicted.",
    "what art|what do you mean by that|how does one do that",
    "One must first discover whether the objection concerns what one said or what the other gentleman imagined one said.",
    "and if the objection is sound|what if the objection is sound",
    "Then one is fortunate to have encountered it. Being wrong in private is no less wrong for being private."
  ],
  [
    "science_accident",
    "science_accident",
    "science",
    "A failed apparatus can be a more interesting companion than a successful one.",
    "why a failed apparatus|why is failure interesting|how so",
    "The successful apparatus frequently confirms what one already expected. The failure may reveal an arrangement one had entirely overlooked.",
    "what do you do first|how do you investigate it",
    "I should begin with the conditions under which it failed, rather than immediately altering every part of it."
  ],
  [
    "science_notes",
    "science_notebook",
    "science",
    "I have a particular distrust of an immaculate notebook.",
    "why distrust it|why an immaculate notebook|what do you mean by that",
    "An actual investigation has interruptions, false starts and corrections. A record with none of those qualities makes me wonder when it was written.",
    "do you leave mistakes in yours|should mistakes be left in",
    "I prefer a correction one can recognize as a correction to an account which gives the impression there was never an error."
  ],
  [
    "science_patience",
    "science_patience",
    "science",
    "There is a distinction between waiting and doing nothing.",
    "what distinction|how are they different|what do you mean by that",
    "Waiting can be a deliberate part of an observation. Doing nothing may merely be an absence of purpose.",
    "do you enjoy waiting|are you good at waiting",
    "Not particularly. But impatience is no reason to disturb a specimen at an inconvenient moment."
  ],
  [
    "science_solitude",
    "science_solitude",
    "company",
    "A second observer can be an exceedingly inconvenient luxury.",
    "why inconvenient|how is that a luxury|what do you mean by that",
    "An independent observer notices the things one has trained oneself not to notice. It can be rather unpleasant to have them pointed out.",
    "do you welcome that|would you welcome it",
    "If the observation is sound, certainly. I do not guarantee that I shall welcome the manner in which it is delivered."
  ],
  [
    "society_gossip",
    "society_gossip",
    "society",
    "A rumour has a curious way of acquiring better clothes as it travels.",
    "how so|what do you mean by that|better clothes",
    "Each person improves it a little before passing it on. By the time it reaches a respectable drawing room it may be quite unrecognizable.",
    "how do you judge a rumour|would you believe it",
    "I should be interested in its source, and whether the source actually witnessed what is being described."
  ],
  [
    "humour_dry",
    "humour_dry",
    "humour",
    "A little vanity is practically indispensable to a good comedy.",
    "why vanity|how so|what do you mean by that",
    "A man who knows perfectly well how ridiculous he is deprives the spectator of half the amusement.",
    "are you vain yourself|what about your own vanity",
    "I should think so. I have no reason to exempt myself from the species I have been describing."
  ],
  [
    "philosophy_age",
    "philosophy_age",
    "philosophy",
    "Experience is rather an expensive form of education.",
    "why expensive|what does it cost|how so",
    "One purchases it with time, and the merchant is remarkably unwilling to return the change.",
    "would you be young again|would you like to be younger",
    "Only if I were permitted to retain what I have learned. Otherwise I should be paying twice for a number of foolish mistakes."
  ],
  [
    "philosophy_progress",
    "philosophy_progress",
    "philosophy",
    "I am especially suspicious of progress announced at a banquet.",
    "why a banquet|why suspicious|what do you mean by that",
    "The applause is rarely a measure of the accomplishment. It is frequently a measure of the importance of the gentleman announcing it.",
    "what would convince you|what would count as progress",
    "A demonstrable improvement in what one can observe or do, preferably one which does not require a speech to establish it."
  ],
  [
    "art_observation",
    "painting",
    "art",
    "A portrait is an interesting exercise in selective observation.",
    "how so|what do you mean by selective observation|why a portrait",
    "The painter chooses which of a man's peculiarities are worth preserving. A photograph performs a different sort of selection.",
    "which do you prefer|do you prefer portraits or photographs",
    "For character, a good portrait. For certain particulars of appearance, a photograph may be more reliable."
  ],
  [
    "garden_growth",
    "flowers",
    "garden",
    "I find a seed an exceptionally interesting little object.",
    "why a seed|what interests you about a seed|how so",
    "It may lie apparently inactive for a considerable interval and yet retain the capacity to develop when conditions become favourable.",
    "what does that tell you|why does that matter",
    "It is an excellent warning against judging the state of a living thing merely by watching it for a few moments."
  ],
  [
    "music_small",
    "music",
    "music",
    "A string quartet can reveal a great deal about cooperation.",
    "how so|what can it reveal|why a string quartet",
    "Each performer has an individual part, yet the result depends on their attention to the others. Mere obedience to the printed page is insufficient.",
    "is that like science|how is that like science",
    "A good collaboration requires individual judgment and a common undertaking. One does not achieve either by making four people play the same note."
  ],
  [
    "friendship",
    "company_friendship",
    "company",
    "Agreement is not my principal criterion for friendship.",
    "what is your criterion|why not agreement|what do you mean by that",
    "I should like to be able to speak without preparing a defence of every remark. That does not require the other person to share my conclusions.",
    "what if a friend disagrees|can friends disagree",
    "Certainly. I should find an acquaintance who never disagreed with me rather difficult to trust."
  ],
  [
    "theatre",
    "theatre_wilde",
    "theatre",
    "There is a particular pleasure in seeing a solemn convention exposed on a stage.",
    "why is that pleasurable|how so|what do you mean by that",
    "One can laugh at a pretension in the theatre that one would be expected to respect at supper afterwards.",
    "do people learn from that|does theatre change people",
    "Occasionally. Though one is quite capable of applauding the exposure of a vice and indulging in it on the way home."
  ],
  [
    "science_imagination",
    "science_imagination",
    "science",
    "The imagination is a particularly agreeable servant and a disastrous master.",
    "how so|why a disastrous master|what do you mean by that",
    "It supplies possible explanations, but it cannot be allowed to decide which of them is true merely because one is fond of it.",
    "how do you choose between them|what decides between them",
    "An observation that distinguishes the explanations is worth rather more than an argument about which is the most attractive."
  ]
]
BY_TRIGGER = {row[1]: row for row in CARDS}

def continuation(card, stage, body):
    index = 4 if stage == 1 else 6
    if re.fullmatch(card[index], body):
        return card[index + 1]
    return None
