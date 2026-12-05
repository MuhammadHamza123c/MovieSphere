export default function GenreFilter({ genres = [], selected, onSelect }) {
  if (!genres || genres.length === 0) return null

  const pillClass = (active) =>
    `px-4 py-1.5 rounded-full text-xs font-semibold tracking-wide transition-all duration-200 cursor-pointer border whitespace-nowrap ${
      active
        ? 'bg-gradient-to-r from-indigo-500 to-purple-500 text-white border-transparent shadow-lg shadow-indigo-500/25'
        : 'msp-glass text-[var(--text-secondary)] border-[var(--border-primary)] hover:text-white hover:border-indigo-400/40'
    }`

  return (
    <div className="flex flex-wrap gap-2">
      <button onClick={() => onSelect('')} className={pillClass(!selected)}>All</button>
      {genres.map(g => (
        <button
          key={g.id}
          onClick={() => onSelect(String(g.id) === selected ? '' : String(g.id))}
          className={pillClass(String(g.id) === selected)}
        >
          {g.name}
        </button>
      ))}
    </div>
  )
}
