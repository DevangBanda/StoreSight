export default function ZonesTable({ zones = [] }) {
  return (
    <div className="panel">
      <div className="panel-title">Zone Summary</div>
      <table className="table">
        <thead>
          <tr>
            <th>Zone</th>
            <th>Current</th>
            <th>Visits</th>
            <th>Avg confidence</th>
          </tr>
        </thead>
        <tbody>
          {zones.map((zone) => (
            <tr key={zone.zoneId}>
              <td>{zone.zoneId}</td>
              <td>{zone.currentOccupancy}</td>
              <td>{zone.visits}</td>
              <td>{zone.avgConfidence}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
