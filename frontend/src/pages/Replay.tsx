import { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import Card from '../components/Card'
import Viewer from '../replay/Viewer'
import { getReplayMetadata, downloadReplay } from '../api/replays'
import { parseReplay } from '../replay/parser'

export default function Replay() {
  const { gameId } = useParams<{ gameId: string }>()
  const [metadata, setMetadata] = useState<any>(null)
  const [events, setEvents] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (gameId) {
      loadReplay(gameId)
    }
  }, [gameId])

  const loadReplay = async (id: string) => {
    try {
      const meta = await getReplayMetadata(id)
      setMetadata(meta)

      const replayData = await downloadReplay(id)
      const parsed = parseReplay(replayData)
      setEvents(parsed)
    } catch (err) {
      console.error('Failed to load replay:', err)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div>로딩 중...</div>
  }

  return (
    <div className="replay-page">
      <h1>리플레이: {gameId}</h1>

      {metadata && (
        <Card title="게임 정보">
          <div className="replay-info">
            <div>승자: Player {metadata.winner}</div>
            <div>총 턴: {metadata.total_turns}</div>
            <div>플레이어: {metadata.players.map((p: any) => p.name).join(' vs ')}</div>
          </div>
        </Card>
      )}

      <Card title="리플레이 뷰어">
        <Viewer events={events} />
      </Card>
    </div>
  )
}

