import EXAMPLES from '../examples.json'
import { sameAnswer } from '../votes.js'

export default function ResultCard({ result, correct }) {
  const right = correct && sameAnswer(result.answer, correct)
  return (
    <div className="result">
      <div className="result-head">
        <h2>Answer</h2>
        {result.saved && <span className="tag">Saved answer</span>}
      </div>
      <p className={result.answer ? 'answer' : 'answer answer-none'}>{result.answer || 'No answer found'}</p>
      {correct && (
        <p className={right ? 'check' : 'check check-wrong'}>
          {right ? '✓ Correct' : `✗ Wrong. The correct answer is ${correct}.`}
        </p>
      )}
      {!result.saved && (
        <dl>
          <div>
            <dt>Tokens</dt>
            <dd>{result.tokens.toLocaleString()}</dd>
          </div>
          <div>
            <dt>Solved in</dt>
            <dd>{result.seconds.toFixed(1)} s</dd>
          </div>
        </dl>
      )}
    </div>
  )
}

export const correctAnswer = (puzzle) => EXAMPLES.find((e) => e.question === puzzle)?.correct_answer
