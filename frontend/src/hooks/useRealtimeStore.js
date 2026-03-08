import { useEffect, useMemo, useState } from 'react'
import { io } from 'socket.io-client'

export default function useRealtimeStore(storeId = 'store_demo') {
  const [livePayload, setLivePayload] = useState(null)

  useEffect(() => {
    const socket = io(import.meta.env.VITE_SOCKET_BASE || window.location.origin, {
      transports: ['websocket', 'polling']
    })

    socket.on('connect', () => {
      socket.emit('subscribe', { storeId })
    })

    socket.on('metrics:update', (payload) => {
      if (payload.storeId === storeId) setLivePayload(payload)
    })

    socket.on('observation:new', (payload) => {
      if (payload.storeId === storeId) setLivePayload((current) => ({ ...current, recentObservation: payload }))
    })

    return () => {
      socket.emit('unsubscribe', { storeId })
      socket.disconnect()
    }
  }, [storeId])

  return useMemo(() => livePayload, [livePayload])
}
