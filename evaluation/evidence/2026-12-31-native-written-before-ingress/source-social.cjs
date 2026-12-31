// Controlled source-side intervention after a host SIGKILL.
// Original co-presence check, relationship update, event log and save.
// Not a human visitor or evidence that a listener read the written sink.
const path=require('node:path'),root=process.argv[2],file=process.argv[3],kind=process.argv[4];
const S=require(path.join(root,'src/store')),H=require(path.join(root,'src/history'));
const E=require(path.join(root,'src/engine')),Soc=require(path.join(root,'src/social'));
const P=require(path.join(root,'src/doctor_world_port'));
const s=S.load(file,H.externalIdentity(path.join(root,'identity.json')),H.readCanon(path.join(root,'canon/Pretorius_v12_450_Events_Complete.jsonl')));
const before=P.observe(s,0);
const event=Soc.shared(s,E.log,kind);
S.save(file,s);
const after=P.observe(s,before.cursor);
console.log(JSON.stringify({before:before.revision,after,event}));
