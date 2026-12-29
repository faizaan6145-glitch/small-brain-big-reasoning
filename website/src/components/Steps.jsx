import { useEffect, useRef, useState } from 'react'

// Shows the model's text one line at a time, then calls onDone.
export default function Steps({ text, onDone }) {
  const lines = text.split('\n').filter((line) => line.trim())
  const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  const [shown, setShown] = useState(still ? lines.length : 1)
  const listRef = useRef(null)
  const done = shown >= lines.length

  useEffect(() => {
    listRef.current.scrollTop = listRef.current.scrollHeight
    if (done) {
      onDone()
      return
    }
    // Long answers speed up, so the reveal never takes more than about 7 seconds.
    const timer = setTimeout(() => setShown(shown + 1), Math.min(600, 7000 / lines.length))
    return () => clearTimeout(timer)
  }, [shown])

  return (
    <div className="steps">
      <h2>How it got there</h2>
      <div ref={listRef} className="steps-list" tabIndex={0} role="group" aria-label="Reasoning">
        {lines.slice(0, shown).map((line, i) => (
          <p key={i}>{line}</p>
        ))}
      </div>
    </div>
  )
}
