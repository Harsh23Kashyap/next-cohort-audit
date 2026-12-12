export const policies = {raw:'Raw rank',calibrated:'Calibrated rank',quota:'Selection quota',source:'Source thresholds'};
export const budgets = [.01,.02,.05,.1,.15,.2,.3,.4,.5];
export function review(data, block, model, budget, policy, note=null) {
  if (!Number.isInteger(block)||block<0||block>7||!['logistic','histogram'].includes(model)||!budgets.includes(budget)||!Object.hasOwn(policies,policy)) throw new Error('Unknown saved study condition.');
  const cell=data.cases.find(c=>c.block===block&&c.model===model&&c.budget===budget);
  if (!cell) throw new Error('Saved condition is missing.');
  return {study:'Next Cohort',block,model,budget,policy,cohort_rows:[25188+2000*block,27188+2000*block],
    evidence:cell[policy],comparison:Object.fromEntries(Object.keys(policies).map(p=>[p,cell[p]])),
    interpretation:'Historical subscription audit. Neither FPR parity nor fixed capacity establishes fairness, need or eligibility. Tie bounds use retrospective labels and are not confidence intervals.',
    protocol_commit:data.protocol_commit,source:data.source,first_output_sha256:data.first_output_sha256,
    manual_review_note:typeof note==='string'&&note.trim()?note.trim():null};
}
