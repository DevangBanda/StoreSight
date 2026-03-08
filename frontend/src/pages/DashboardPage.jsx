import { useEffect, useState } from 'react'
import api from '../api/client'
import { useAuth } from '../utils/auth'
import useRealtimeStore from '../hooks/useRealtimeStore'
import KpiCard from '../components/KpiCard'
import LinePanel from '../components/LinePanel'
import EventsList from '../components/EventsList'
import ZonesTable from '../components/ZonesTable'

export default function DashboardPage() {
  const auth = useAuth()
  const [summary, setSummary] = useState(null)
  const [series, setSeries] = useState([])
  const [events, setEvents] = useState([])
  const [zones, setZones] = useState([])
  const realtime = useRealtimeStore('store_demo')

  useEffect(() => {
    const load = async () => {
      const [summaryRes, seriesRes, eventsRes, zonesRes] = await Promise.all([
        api.get('/dashboard/summary'),
        api.get('/dashboard/timeseries?minutes=60'),
        api.get('/dashboard/events?limit=12'),
        api.get('/dashboard/zones')
      ])
      setSummary(summaryRes.data)
      setSeries(seriesRes.data)
      setEvents(eventsRes.data)
      setZones(zonesRes.data)
    }
    load()
  }, [])

  useEffect(() => {
    if (!realtime) return
    if (typeof realtime.occupancy === 'number') {
      setSummary((current) => current ? { ...current, liveOccupancy: realtime.occupancy, lastUpdated: realtime.timestamp } : current)
      setSeries((current) => [...current.slice(-59), { timestamp: realtime.timestamp, occupancy: realtime.occupancy, entries: realtime.entries }])
    }
    if (realtime.recentObservation) {
      setEvents((current) => [realtime.recentObservation, ...current].slice(0, 12))
    }
    if (realtime.zoneCounts) {
      setZones((current) => current.map((zone) => ({ ...zone, currentOccupancy: realtime.zoneCounts[zone.zoneId] ?? zone.currentOccupancy })))
    }
  }, [realtime])

  if (!summary) {
    return <div className="page"><div className="panel">Loading dashboard…</div></div>
  }

  return (
    <div className="page">
      <header className="header">
        <div>
          <h1>Store Intelligence</h1>
          <p className="muted">Real-time retail traffic analytics</p>
        </div>
        <div className="header-actions">
          <span className="muted">{auth.session.user.name}</span>
          <button onClick={auth.logout}>Log out</button>
        </div>
      </header>

      <section className="grid kpi-grid">
        <KpiCard label="Live occupancy" value={summary.liveOccupancy} hint="Current tracked people" />
        <KpiCard label="Entries last hour" value={summary.entriesLastHour} hint="Approximate unique arrivals" />
        <KpiCard label="Avg occupancy" value={summary.avgOccupancyLastHour} hint="Rolling 60-minute mean" />
        <KpiCard label="Active zones" value={summary.activeZones} hint="Zones with movement data" />
      </section>

      <section className="grid main-grid">
        <LinePanel data={series} />
        <EventsList events={events} />
      </section>

      <section>
        <ZonesTable zones={zones} />
      </section>
    </div>
  )
}
