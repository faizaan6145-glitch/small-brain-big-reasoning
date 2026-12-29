import {
  BoatIcon,
  Chair01Icon,
  LockIcon,
  Navigation03Icon,
  PuzzleIcon,
  UserMultipleIcon,
} from '@hugeicons/core-free-icons'
import { HugeiconsIcon } from '@hugeicons/react'
import EXAMPLES from '../examples.json'
import { QUESTION_GROUPS } from '../questions.js'

const QUESTIONS = QUESTION_GROUPS.flatMap((group) => group.questions)

// Kept in this order, with the wrong one: showing a mistake is the point.
const LOOK = {
  blood: { name: 'Family', icon: UserMultipleIcon },
  direction: { name: 'Directions', icon: Navigation03Icon },
  seating: { name: 'Seating', icon: Chair01Icon },
  boats: { name: 'Boat trip', icon: BoatIcon },
  coding: { name: 'Letter code', icon: LockIcon },
}
const GROUP = { seen: 'Trained type', harder: 'Harder', unseen: 'New type' }

export default function Examples({ puzzle, loading, onPick }) {
  return (
    <section className="examples" aria-label="Puzzles to try">
      <h2>Chosen examples</h2>
      {EXAMPLES.map(({ type, group, question }) => (
        <button key={type} type="button" disabled={loading} onClick={() => onPick(question)}>
          <HugeiconsIcon icon={LOOK[type].icon} size={20} strokeWidth={2} />
          {LOOK[type].name}
          <small>{GROUP[group]}</small>
        </button>
      ))}
      <div className="more">
        <HugeiconsIcon icon={PuzzleIcon} size={20} strokeWidth={2} />
        <select
          aria-label="More questions"
          disabled={loading}
          value={QUESTIONS.some(({ text }) => text === puzzle) ? puzzle : ''}
          onChange={(event) => onPick(event.target.value)}
        >
          <option value="" disabled>
            More puzzles
          </option>
          {QUESTION_GROUPS.map(({ label, questions }) => (
            <optgroup key={label} label={label}>
              {questions.map(({ name, text }) => (
                <option key={name} value={text}>
                  {name}
                </option>
              ))}
            </optgroup>
          ))}
        </select>
      </div>
    </section>
  )
}
