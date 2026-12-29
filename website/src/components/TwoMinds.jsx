import { AGREE, sameAnswer, vote } from '../votes.js'

function Votes({ name, note, answers, winner }) {
  return (
    <div className="mind">
      <h3>{name}</h3>
      <p>{note}</p>
      <ol>
        {answers.map((answer, i) => (
          <li key={i} data-win={answer && sameAnswer(answer, winner) ? '' : undefined}>
            {answer || 'No answer'}
          </li>
        ))}
      </ol>
    </div>
  )
}

// winner is only known once every vote is in; until then the leading answer is marked.
export default function TwoMinds({ trained, base, winner, saved, loading }) {
  const { answer, share } = vote(trained)
  const agree = Math.round(share * trained.length)
  const split = share < AGREE
  return (
    <section className="minds" aria-label="Two minds">
      <Votes
        name="Trained mind"
        note={`${agree > 1 ? `${agree} of ${trained.length} agree` : 'No two agree'}. ${split ? 'Not enough, so a second mind votes.' : 'That is enough.'}`}
        answers={trained}
        winner={winner || answer}
      />
      {base ? (
        <Votes name="Untrained mind" note="Each of these votes counts half." answers={base} winner={winner} />
      ) : (
        <div className="mind">
          <h3>Untrained mind</h3>
          <p>
            {!split && 'Not asked this time.'}
            {split && loading && 'Voting now…'}
            {split &&
              saved &&
              'It votes when the model is running. This saved answer only has the trained mind’s votes.'}
          </p>
        </div>
      )}
    </section>
  )
}
