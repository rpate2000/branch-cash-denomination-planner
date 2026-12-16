const assert=require('node:assert/strict'), evaluate=require('./model');require('./data');
const base={region:-1,season:-1,denom:-1,reserve:0,supply:100,surge:100};
for(const region of [-1,0,1,2,3])for(const season of [-1,0,1,2,3])for(const reserve of [0,20,45,70])for(const supply of [75,100,125])for(const surge of [100,130,165]){
 const p={...base,region,season,reserve,supply,surge}, out=evaluate(GROUPS,p);
 for(const x of out.rows){
  assert.equal(x.filledRegular+x.filledCritical+x.end,x.stock);
  assert.ok(x.filledRegular<=x.regular&&x.filledCritical<=x.critical&&x.end>=0);
 }
}
assert.equal(evaluate(GROUPS,base).total.filledCritical,31927);
assert.equal(evaluate(GROUPS,{...base,reserve:45}).total.filledCritical,127976);
assert.equal(evaluate(GROUPS,{...base,region:7}).total.groups,0);
// Small reference fixture: routine backfill recovers unused reserve.
assert.deepEqual(evaluate([[0,0,0,22,4,20]],{...base,reserve:10}).rows[0],{denomination:10,groups:1,stock:20,regular:22,critical:4,filledRegular:16,filledCritical:4,end:0});
console.log('900 policy combinations and hand-calculated fixtures pass');
