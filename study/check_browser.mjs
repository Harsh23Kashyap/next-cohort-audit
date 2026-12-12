import fs from 'node:fs';
import assert from 'node:assert/strict';
import {review,policies,budgets} from '../website/engine.mjs';
const root=new URL('../',import.meta.url);
const data=JSON.parse(fs.readFileSync(new URL('website/evidence.json',root)));
const original=fs.readFileSync(new URL('results/first-cells.jsonl',root),'utf8').trim().split('\n').map(JSON.parse);
let checked=0;
for (const c of original) for(const p of Object.keys(policies)) {
  const result=review(data,c.block,c.model,c.budget,p,' owner note ');
  const expected=structuredClone(c[p]);delete expected.selected_ids;
  assert.deepEqual(result.evidence,expected);assert.equal(result.manual_review_note,'owner note');
  assert.equal(review(data,c.block,c.model,c.budget,p).manual_review_note,null);
  assert.deepEqual(result.cohort_rows,[25188+2000*c.block,27188+2000*c.block]);checked++;
}
for (const args of [[-1,'logistic',.1,'raw'],[8,'logistic',.1,'raw'],[0,'invented',.1,'raw'],[0,'logistic',.11,'raw'],[0,'logistic',.1,'invented']]) assert.throws(()=>review(data,...args));
assert.equal(checked,576);assert.equal(budgets.length,9);
console.log(`${checked} source-bound aggregate reviews/exports and bad inputs pass.`);
