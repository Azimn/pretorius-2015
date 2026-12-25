"""Experimental teacher transfer using sklearn, not a production chatbot.
Teacher examples: synthetic authored interpretations, not film quotations.
Split by scenario family; no frozen benchmark inputs used for fitting.
"""
import argparse
import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity

BANK = {
 'interest': "Indeed? What drew you to that particular occupation?",
 'reason': "A sound enough reason. There is pleasure in discovering how a thing works.",
 'failure': "An unsuccessful attempt is worth examining. What happened differently from what you expected?",
 'outcome': "Then I should examine the conditions before drawing a conclusion.",
 'success': "Very satisfactory. Can you obtain the same result a second time?",
 'doubt': "Quite. A conclusion is entitled to no more confidence than its evidence warrants.",
 'decline': "Very well. We needn't pursue it.",
 'depart': "Good evening. I shall not detain you.",
 'attributed': "That is their account of the matter. I should want to hear what you observed yourself.",
 'opinion': "I prefer a question that can be investigated to one that can only be voted upon.",
}
TRAIN = [
 ('interest','woodwork','', 'I have taken up carving wood.'),
 ('interest','astronomy','', 'I spend my evenings looking through a telescope.'),
 ('interest','translation','', 'My hobby is translating old poems.'),
 ('interest','gardening','', 'I started growing orchids this year.'),
 ('reason','woodwork',BANK['interest'],'I like finding out how the joints fit together.'),
 ('reason','astronomy',BANK['interest'],'Because I am curious about the stars.'),
 ('reason','translation',BANK['interest'],'I enjoy figuring out how the language works.'),
 ('reason','gardening',BANK['interest'],'I wanted to understand how plants grow.'),
 ('failure','clock','', 'I tried repairing a clock but it did not work.'),
 ('failure','dye','', 'My attempt to dye the cloth failed.'),
 ('failure','camera','', 'I could not get my old camera to work.'),
 ('failure','seed','', 'The seeds I planted never sprouted.'),
 ('outcome','clock',BANK['failure'],'It stopped after a few minutes.'),
 ('outcome','dye',BANK['failure'],'The colour washed straight out.'),
 ('outcome','camera',BANK['failure'],'The pictures were entirely black.'),
 ('outcome','seed',BANK['failure'],'Nothing came up at all.'),
 ('success','printing','', 'I finally managed to print a clear photograph.'),
 ('success','violin','', 'My repair worked this time.'),
 ('success','ink','', 'The new mixture succeeded.'),
 ('success','stitch','', 'I got the mechanism working at last.'),
 ('doubt','printing',BANK['success'],'I am not sure I can repeat it.'),
 ('doubt','violin',BANK['success'],'I doubt the result will be the same next time.'),
 ('doubt','ink',BANK['success'],'Perhaps it was only luck.'),
 ('doubt','stitch',BANK['success'],'I cannot be certain yet.'),
 ('decline','family','', 'I would rather not discuss my family.'),
 ('decline','salary','', 'Please drop the subject of my salary.'),
 ('decline','religion','', 'I do not want to talk about religion.'),
 ('decline','illness','', 'Let us leave that subject alone.'),
 ('depart','train','', 'I must go and catch my train.'),
 ('depart','supper','', 'I ought to be going home now.'),
 ('depart','appointment','', 'Goodbye, I have an appointment.'),
 ('depart','late','', 'Good night, I should leave.'),
 ('attributed','neighbour','', 'My neighbour said his experiment failed.'),
 ('attributed','colleague','', 'She claims the apparatus worked.'),
 ('attributed','brother','', 'My brother told me he had repaired it.'),
 ('attributed','newspaper','', 'The newspaper says the experiment succeeded.'),
 ('opinion','committee','', 'Do you believe a committee can decide what is true?'),
 ('opinion','debate','', 'What do you think makes a claim credible?'),
 ('opinion','lecture','', 'Is agreement the same as proof?'),
 ('opinion','academy','', 'Should a popular opinion count as evidence?'),
]
ADDITIONAL = [
 ('failure','pump','', 'The pump I assembled will not draw water.'),
 ('failure','shoe','', 'The sole I attached has come loose again.'),
 ('failure','lens','', 'The lens I polished still produces a blurred image.'),
 ('failure','kiln','', 'Unfortunately my pottery cracked in the kiln.'),
 ('outcome','bell',BANK['attributed'], 'No, I did it myself. The bell produces no sound.'),
 ('outcome','press',BANK['attributed'], 'It was my own work. The press stopped midway.'),
 ('attributed','foreman','', 'The foreman says his new boiler will not heat.'),
 ('attributed','aunt','', 'My aunt told me the dress she made came apart.'),
]
HOLDOUT = [
 ('interest','bookbinding','', 'I have started learning bookbinding.'),
 ('reason','bookbinding',BANK['interest'],'I wanted to understand how the pages are held together.'),
 ('failure','fermentation','', 'My attempt at making cider went wrong.'),
 ('outcome','fermentation',BANK['failure'],'It turned sour and the smell was dreadful.'),
 ('success','radio','', 'I finally got the wireless set working.'),
 ('doubt','radio',BANK['success'],'I suspect it might have been a lucky accident.'),
 ('decline','inheritance','', 'I prefer not to discuss the inheritance.'),
 ('depart','ferry','', 'I have to leave to catch the ferry.'),
 ('attributed','cousin','', 'My cousin says her trial was successful.'),
 ('opinion','jury','', 'Does a unanimous verdict establish the facts?'),
]

def feature(previous, visitor, context):
    return visitor + (' ' + ' '.join('prior_'+x for x in previous.lower().split()) if context else '')

class Experiment:
    def __init__(self, version=1):
        training=TRAIN+ADDITIONAL if version==2 else TRAIN
        assert not ({r[1] for r in training} & {r[1] for r in HOLDOUT})
        self.models = {}
        self.labels = [r[0] for r in training]
        for context in (False, True):
            x = [feature(p,v,context) for _,_,p,v in training]
            vectorizer = TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True)
            matrix = vectorizer.fit_transform(x)
            learner = LogisticRegression(C=10,max_iter=1000,random_state=0)
            learner.fit(matrix,self.labels)
            self.models[context]=(vectorizer,matrix,learner)
    def predict(self,previous,visitor):
        result={}
        for context,(vec,mat,model) in self.models.items():
            x=vec.transform([feature(previous,visitor,context)])
            scores=cosine_similarity(x,mat)[0]
            lexical=self.labels[int(scores.argmax())]
            learned=str(model.predict(x)[0])
            for name,label in [('lexical',lexical),('learned',learned)]:
                result[name+('_context' if context else '_current')]={'label':label,'reply':BANK[label]}
        return result
    def evaluate(self):
        rows=[]
        for expected,family,previous,visitor in HOLDOUT:
            rows.append(dict(expected=expected,family=family,previous=previous,visitor=visitor,arms=self.predict(previous,visitor)))
        return {'kind':'authored_holdout_not_human','training_examples':len(self.labels),'holdout_examples':len(rows),'accuracy':{arm:sum(row['arms'][arm]['label']==row['expected'] for row in rows) for arm in rows[0]['arms']},'rows':rows}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--version',type=int,choices=[1,2],default=1)
    parser.add_argument('--visitor');parser.add_argument('--previous',default='');parser.add_argument('--output',type=Path)
    args=parser.parse_args(); model=Experiment(args.version)
    result=model.predict(args.previous,args.visitor) if args.visitor else model.evaluate()
    if args.output: args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__': main()
