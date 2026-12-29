import PromptBar from './PromptBar.jsx'

export default function PuzzleInput({ puzzle, loading, onChange, onSolve, onStop, onClear }) {
  return (
    <PromptBar
      value={puzzle}
      onChange={onChange}
      onClear={onClear}
      onSend={onSolve}
      onStop={onStop}
      busy={loading}
      placeholder="Paste your puzzle here"
      sources={[]}
      commands={[]}
      models={[]}
      efforts={[]}
      background="#ffffffd9"
      color="var(--ink)"
      width={1000}
      radius={32}
      maxRows={6}
    />
  )
}
