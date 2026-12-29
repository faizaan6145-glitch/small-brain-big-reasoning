import { useEffect, useRef } from 'react'
import './Buddy.css'

// mood: idle | thinking | happy | sad. Decorative: the text beside it says the same thing.
export default function Buddy({ mood }) {
  const ref = useRef(null)

  // The eyes follow the mouse.
  useEffect(() => {
    if (!window.matchMedia('(pointer: fine) and (prefers-reduced-motion: no-preference)').matches) return
    function look(event) {
      const box = ref.current.getBoundingClientRect()
      const x = (event.clientX - box.left - box.width / 2) / window.innerWidth
      const y = (event.clientY - box.top - box.height / 2) / window.innerHeight
      ref.current.style.setProperty('--look-x', x.toFixed(3))
      ref.current.style.setProperty('--look-y', y.toFixed(3))
    }
    window.addEventListener('pointermove', look, { passive: true })
    return () => window.removeEventListener('pointermove', look)
  }, [])

  return (
    <div ref={ref} className="buddy" data-mood={mood} aria-hidden="true">
      <div className="buddy-float">
        <div className="buddy-halo" />
        <div className="buddy-ball">
          <div className="buddy-eyes">
            <span />
            <span />
          </div>
        </div>
      </div>
      <div className="buddy-shadow" />
    </div>
  )
}
