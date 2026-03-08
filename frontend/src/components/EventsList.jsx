export default function EventsList({ events = [] }) {
  return (
    <div className="panel">
      <div className="panel-title">Recent Events</div>
      <div className="events-list">
        {events.map((event, index) => (
          <div className="event-row" key={`${event.track_id}-${index}`}>
            <div>
              <strong>{event.event_type}</strong>
              <div className="muted">Track {event.track_id}</div>
            </div>
            <div>
              <div>{event.zone_id || 'unassigned'}</div>
              <div className="muted">{new Date(event.timestamp).toLocaleTimeString()}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
