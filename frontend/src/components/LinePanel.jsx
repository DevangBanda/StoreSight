export default function LinePanel({ data = [] }) {
  const max = Math.max(...data.map((item) => item.occupancy || 0), 1)
  const points = data.map((item, index) => {
    const x = (index / Math.max(data.length - 1, 1)) * 100
    const y = 100 - ((item.occupancy || 0) / max) * 100
    return `${x},${y}`
  }).join(' ')

  return (
    <div className="panel">
      <div className="panel-title">Occupancy Trend</div>
      <svg viewBox="0 0 100 100" className="chart">
        <polyline points={points} fill="none" stroke="currentColor" strokeWidth="2" />
      </svg>
    </div>
  )
}
