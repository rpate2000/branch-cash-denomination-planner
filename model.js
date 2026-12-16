function evaluate(data, p){
 const rows=[10,20,50].map(denomination=>({denomination,groups:0,stock:0,regular:0,critical:0,filledRegular:0,filledCritical:0,end:0}));
 for (const [region,season,d,r,t,s] of data) {
  if ((p.region>=0&&region!==p.region)||(p.season>=0&&season!==p.season)||(p.denom>=0&&d!==p.denom)) continue;
  const available=Math.floor(s*p.supply/100), target=Math.floor(t*p.surge/100);
  const regular=Math.min(r,Math.max(0,available-p.reserve));
  const critical=Math.min(target,available-regular);
  const backfill=Math.min(r-regular,available-regular-critical);
  const x=rows[d];x.groups++; x.stock+=available;x.regular+=r;x.critical+=target;x.filledRegular+=regular+backfill;x.filledCritical+=critical;x.end+=available-regular-critical-backfill;
 }
 const total=Object.fromEntries(Object.keys(rows[0]).slice(1).map(k=>[k,rows.reduce((a,x)=>a+x[k],0)]));
 return {rows,total};
}
if(typeof module!=='undefined')module.exports=evaluate; else globalThis.evaluate=evaluate;
