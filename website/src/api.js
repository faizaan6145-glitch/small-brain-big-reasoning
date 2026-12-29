import EXAMPLES from './examples.json'
import { AGREE, finalAnswer, sameAnswer, vote } from './votes.js'

const MODEL_URL = 'http://localhost:8000/v1/chat/completions'
// The model was trained with exactly this message.
const SYSTEM =
  'You are an expert at logic and aptitude puzzles. Solve the puzzle step by step, concisely. ' +
  "Finish with a final line of the form 'ANSWER: <answer>'."

class Unreachable extends Error {}

// Five full answers from one mind: 'trained' or 'base' (untrained).
async function askModel(puzzle, model, signal) {
  const response = await fetch(MODEL_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      model,
      messages: [
        { role: 'system', content: SYSTEM },
        { role: 'user', content: puzzle },
      ],
      n: 5,
      temperature: 0.7,
      top_p: 0.95,
      max_tokens: 1024,
      chat_template_kwargs: { enable_thinking: false },
    }),
    signal,
  }).catch((err) => {
    throw err.name === 'AbortError' ? err : new Unreachable()
  })
  const data = await response.json().catch(() => null)
  if (!response.ok || !data) throw new Error(data?.error?.message || `The model failed (error ${response.status}).`)
  return { texts: data.choices.map((c) => c.message.content), tokens: data.usage?.completion_tokens ?? 0 }
}

// Resolves to { answer, reasoning, trained, base, tokens, seconds, saved }. base is null when it was not asked.
// onTrained gets the trained mind's five answers as soon as they are in. Throw an Error to show a message on the page.
export async function solvePuzzle(puzzle, { signal, onTrained }) {
  const start = performance.now()
  try {
    const first = await askModel(puzzle, 'trained', signal)
    const trained = first.texts.map(finalAnswer)
    onTrained(trained)
    const second = vote(trained).share < AGREE ? await askModel(puzzle, 'base', signal) : null
    const base = second && second.texts.map(finalAnswer)
    const { answer } = vote(trained, base ?? [])
    const texts = [...first.texts, ...(second?.texts ?? [])]
    return {
      answer,
      reasoning: texts.find((text) => answer && sameAnswer(finalAnswer(text), answer)) ?? texts[0],
      trained,
      base,
      tokens: first.tokens + (second?.tokens ?? 0),
      seconds: (performance.now() - start) / 1000,
      saved: false,
    }
  } catch (err) {
    if (!(err instanceof Unreachable)) throw err
    const example = EXAMPLES.find((e) => e.question === puzzle)
    if (!example) throw new Error('The model isn’t running. Start it, or pick a chosen example to see a saved answer.')
    return {
      answer: example.model_answer,
      reasoning: example.model_output,
      trained: example.five_votes,
      base: null,
      saved: true,
    }
  }
}
