const MINDS = [
  { name: 'Untrained', color: '#9a94c4', rows: [['1 answer', 0.38], ['5 votes', 0.45]] },
  { name: 'Trained', color: '#8a74ec', rows: [['1 answer', 0.59], ['5 votes', 0.67]] },
  { name: 'Two minds', color: 'var(--glow-bar)', best: true, rows: [['Both vote', 0.69]] },
]

export default function Scores() {
  return (
    <section className="panel scores">
      <h2>Two minds score higher than one</h2>
      <p>Score on our own test of 600 puzzles, using the official formula. 1 is a perfect score.</p>
      <table>
        <colgroup>
          <col className="names" />
          <col className="setups" />
          <col />
        </colgroup>
        <thead className="hidden">
          <tr>
            <th scope="col">Mind</th>
            <th scope="col">Setup</th>
            <th scope="col">Score</th>
          </tr>
        </thead>
        {MINDS.map(({ name, color, best, rows }) => (
          <tbody key={name} data-best={best ? '' : undefined} style={{ '--bar': color }}>
            {rows.map(([setup, score], i) => (
              <tr key={setup}>
                {i === 0 && (
                  <th scope="rowgroup" rowSpan={rows.length}>
                    {name}
                  </th>
                )}
                <td className="setup">{setup}</td>
                <td className="score">
                  <span className="track">
                    <span className="bar" style={{ width: `${score * 100}%` }} />
                  </span>
                  <strong>{score.toFixed(2)}</strong>
                </td>
              </tr>
            ))}
          </tbody>
        ))}
      </table>
      <div className="axis" aria-hidden="true">
        <span>0</span>
        <span>0.5</span>
        <span>1</span>
      </div>
    </section>
  )
}
