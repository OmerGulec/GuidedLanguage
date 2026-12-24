export const meta = {
  name: 'translation-wave',
  description: 'Translate or review a wave of GuidedLanguage batches, one fresh agent per batch (or per three to review)',
  phases: [
    { title: 'Translate', detail: 'one chat-translator per batch' },
    { title: 'Review', detail: 'one chat-reviewer per three batches' },
  ],
}

const CONTENT = 'F:\\Projects\\GuidedLanguage\\content\\ja\\translations\\'
const WORK = 'F:\\Projects\\GuidedLanguage\\data\\translating\\'

// The kind of texts in the batches: 'fiction' (stories and scenes) or 'chats'.
const { job, kind, batches } = args
const INSTRUCTIONS = { fiction: `${CONTENT}fiction.md`, chats: `${CONTENT}instructions.md` }[kind]
if (!INSTRUCTIONS) throw new Error(`kind is fiction or chats, not ${kind}`)
const OF_THIS_KIND = {
  fiction: `
These are fiction: names of people and places are right in Japanese; a word such as 姉さん that only says who somebody is should be in English, and 財団 on its own is "the Foundation". If a text is sexual, name it in your reply.`,
  chats: '',
}[kind]

function translate(batch) {
  const prompt = `Instructions: ${INSTRUCTIONS}
Input: ${WORK}${batch}.txt
Output: ${WORK}${batch}.tsv`
  return agent(prompt, { agentType: 'chat-translator', effort: 'medium', label: `translate ${batch}`, phase: 'Translate' })
    .then(reply => ({ batches: [batch], reply }))
}

function review(group) {
  const [first, ...rest] = group
  const beside = rest.map(b => `${b}.beside.txt`).join(' and ')
  const findings = group.map(b => `${b}.findings.tsv`).join(', ')
  const prompt = `Instructions they followed: ${INSTRUCTIONS}
How to check: ${CONTENT}check.md
Check: ${WORK}${first}.beside.txt${rest.length ? `, and ${beside} beside it` : ''}
Findings, one file for each: ${findings} in the same folder${OF_THIS_KIND}`
  return agent(prompt, { agentType: 'chat-reviewer', effort: 'medium', label: `review ${group.join(' ')}`, phase: 'Review' })
    .then(reply => ({ batches: group, reply }))
}

let units
if (job === 'review') {
  phase('Review')
  const groups = []
  for (let i = 0; i < batches.length; i += 3) groups.push(batches.slice(i, i + 3))
  units = await parallel(groups.map(g => () => review(g)))
} else {
  phase('Translate')
  units = await parallel(batches.map(b => () => translate(b)))
}

const failed = units.filter(u => !u || !u.reply)
const plain = units.filter(u => u && u.reply && u.reply.trim().toLowerCase().replace('.', '') === 'done')
return {
  finished: units.length - failed.length,
  failed: failed.map(u => (u ? u.batches : 'unknown')),
  saidOnlyDone: plain.flatMap(u => u.batches),
  replies: units.filter(u => u && u.reply && !plain.includes(u)).map(u => `${u.batches.join(' ')}: ${u.reply}`),
}
