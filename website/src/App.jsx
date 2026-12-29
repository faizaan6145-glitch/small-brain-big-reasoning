import { useRef, useState } from 'react'
import { solvePuzzle } from './api.js'
import Buddy from './components/Buddy.jsx'
import Examples from './components/Examples.jsx'
import LatticeLoader from './components/LatticeLoader.jsx'
import PuzzleInput from './components/PuzzleInput.jsx'
import ResultCard, { correctAnswer } from './components/ResultCard.jsx'
import Scores from './components/Scores.jsx'
import Steps from './components/Steps.jsx'
import TwoMinds from './components/TwoMinds.jsx'
import { sameAnswer } from './votes.js'

export default function App() {
  const [puzzle, setPuzzle] = useState('')
  const [result, setResult] = useState(null)
  const [trained, setTrained] = useState(null)
  const [told, setTold] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const request = useRef(null)
  const mainRef = useRef(null)

  function clearOutput() {
    setResult(null)
    setTrained(null)
    setTold(false)
    setError('')
  }

  // An old answer must never sit next to a different puzzle.
  function changePuzzle(text) {
    setPuzzle(text)
    clearOutput()
  }

  // Focus moves to the box so Enter solves; skipped on touch, where it would open the keyboard.
  function pickExample(text) {
    changePuzzle(text)
    if (window.matchMedia('(pointer: fine)').matches) mainRef.current.querySelector('textarea').focus()
  }

  async function handleSolve() {
    const current = (request.current = new AbortController())
    clearOutput()
    setLoading(true)
    window.scrollTo(0, 0) // a long puzzle pushes the box, and the page, far down
    try {
      const answer = await solvePuzzle(puzzle.trim(), {
        signal: current.signal,
        onTrained: (votes) => current === request.current && setTrained(votes),
      })
      if (current === request.current) setResult(answer)
    } catch (err) {
      if (current === request.current) setError(err.message || 'Unknown error.')
    } finally {
      if (current === request.current) setLoading(false)
    }
  }

  function handleStop() {
    request.current.abort()
    request.current = null
    setTrained(null)
    setLoading(false)
  }

  const correct = correctAnswer(puzzle.trim())
  const wrong = result && (!result.answer || (correct && !sameAnswer(result.answer, correct)))
  const mood = loading || (result && !told) ? 'thinking' : error || wrong ? 'sad' : result ? 'happy' : 'idle'
  const votes = result?.trained ?? trained

  return (
    <>
      <div className="backdrop" aria-hidden="true">
        <span className="blob" />
        <span className="sphere sphere-pink" />
        <span className="sphere sphere-rose" />
        <span className="ring" />
        <span className="sphere sphere-blue" />
        <span className="sphere sphere-sky" />
        <span className="sparkle" />
        <span className="sparkle" />
      </div>

      <div className="panel">
        <header>
          <h1>Small Brain, Big Reasoning</h1>
          <p>Team Zentrixx</p>
          <p>One small AI model answers as two minds, then they vote.</p>
        </header>

        <main ref={mainRef}>
          <section className="output" data-view={error ? 'error' : result ? 'result' : 'ask'} aria-label="Result">
            {result && <Steps text={result.reasoning} onDone={() => setTold(true)} />}
            <Buddy mood={mood} />
            <div className="says" aria-live="polite">
              {error && (
                <div className="error">
                  <strong>That puzzle didn’t get solved</strong>
                  <p>{error}</p>
                  <p>Your puzzle is still in the box. Press Enter or the arrow to try again.</p>
                </div>
              )}
              {result && told && <ResultCard result={result} correct={correct} />}
              {loading && (
                <div className="headline">
                  <p>Give me a moment.</p>
                  <LatticeLoader label="Thinking…" color="var(--accent)" cellSize={7} gap={3} fontSize={26} />
                </div>
              )}
              {mood === 'idle' && (
                <div className="headline">
                  <p>Hello!</p>
                  <p>Which puzzle shall we solve?</p>
                </div>
              )}
            </div>
          </section>

          {votes && (
            <TwoMinds
              trained={votes}
              base={result?.base}
              winner={result?.answer}
              saved={result?.saved}
              loading={loading}
            />
          )}

          <Examples puzzle={puzzle} loading={loading} onPick={pickExample} />

          <PuzzleInput
            puzzle={puzzle}
            loading={loading}
            onChange={changePuzzle}
            onSolve={handleSolve}
            onStop={handleStop}
            onClear={() => changePuzzle('')}
          />
        </main>
      </div>

      <Scores />
    </>
  )
}
