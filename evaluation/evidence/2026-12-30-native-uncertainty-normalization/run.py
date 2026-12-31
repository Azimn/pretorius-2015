import csv, subprocess, sqlite3, json
cases=[["I cannot say.",1],["I do not know.",1],["I don't know.",1],["I am not sure.",1],["I could not tell.",1],["I'm not certain.",1],["I cannot say",1],["i do not know.",1],["I DON'T KNOW.",1],["I am not sure.  ",1],["I could not tell",1],["I'm not certain",1],["i cannot tell",1],["I Do Not Know",1],["I do not know. Why?",0],["I cannot say?",0],["I cannot speak.",0],["He said \"I cannot say.\"",0],["I cannot say anything.",0],["I do not know!",0],["I could not say that.",0],["I'm not sure whether it worked.",0],["I do not know..",0],["I can't know.",0],[" I cannot say.",0],["I  cannot say.",0],["I am not sure; however",0],["I do not know. Goodbye.",0],["I am not certain about this.",0],["",0]]
db=sqlite3.connect(":memory:")
patterns=["I hear % say: I cannot %","I hear % say: I could not %","I hear % say: I do not %","I hear % say: I don't %","I hear % say: I am not %","I hear % say: I'm not %"]
pred=" OR ".join("? LIKE '"+p.replace("'","''")+"'" for p in patterns)
rows=[]
for s,expected in cases:
    old,new=map(int,subprocess.check_output(["./check",s],text=True).split())
    eligible=db.execute("SELECT "+pred,["I hear Henry say: "+s]*len(patterns)).fetchone()[0]
    rows.append(dict(input=s,expected=expected,sql_prefilter=eligible,base=old*eligible,candidate=new*eligible))
summary={k:sum(r[k]==r["expected"] for r in rows) for k in ["base","candidate"]}
summary["total"]=len(rows)
print(json.dumps({"summary":summary,"rows":rows},indent=2))
assert all(r["candidate"]==r["expected"] for r in rows)
