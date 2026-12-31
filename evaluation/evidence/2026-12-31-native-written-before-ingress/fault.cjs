// Test-only instrumentation. The actual host, executable and provider are unchanged.
// SIGKILL the host exactly at selected subprocess boundaries.
const cp=require('node:child_process');
const actual=cp.spawnSync;
const mode=process.env.WRITTEN_CRASH;
cp.spawnSync=function(program,args,options){
 const ack=args[0]==='certified-tower-expression-ack';
 const pulse=String(args[0]).endsWith('/src/doctor_world_cli.js')&&
   options?.input&&JSON.parse(options.input).op==='pulse';
 if(mode==='before-ack'&&ack)process.kill(process.pid,'SIGKILL');
 const res=actual.apply(this,arguments);
 if(res.status===0&&((mode==='after-ack'&&ack)||(mode==='after-pulse'&&pulse)))
   process.kill(process.pid,'SIGKILL');
 return res;
};
