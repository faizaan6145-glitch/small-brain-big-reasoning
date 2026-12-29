// The "two minds" rules, the same as compare_votes.py and solve.py in the model repo.
export const AGREE = 0.61
export const BASE_WEIGHT = 0.5

const ANSWER = /ANSWER[*_`]*\s*[:：]\s*(.+)/gi

// The text after the last "ANSWER:", or '' when the model never wrote one.
export function finalAnswer(text) {
  const last = [...text.matchAll(ANSWER)].at(-1)
  if (!last) return ''
  // "Final answer:\nANSWER: X" matches once, as "ANSWER: X", so look inside it again.
  return finalAnswer(last[1]) || last[1].replace(/^[\s*_`"']+|[\s*_`"']+$/g, '')
}

const key = (answer) => answer.toLowerCase().replace(/^[\s*`"']+|[\s*`"'.]+$/g, '')

export const sameAnswer = (a, b) => {
  const number = (text) => Number(key(text).replace(/,/g, '') || NaN)
  return key(a) === key(b) || number(a) === number(b)
}

// Returns the winning answer and its share of all votes. Tries with no answer count against the share.
export function vote(trained, base = []) {
  const totals = new Map()
  const add = (answers, weight) =>
    answers.forEach((a) => key(a) && totals.set(key(a), (totals.get(key(a)) || 0) + weight))
  add(trained, 1)
  add(base, BASE_WEIGHT)
  const best = Math.max(0, ...totals.values())
  const answer = [...trained, ...base].find((a) => key(a) && totals.get(key(a)) === best) || ''
  return { answer, share: best / (trained.length + base.length * BASE_WEIGHT) }
}
