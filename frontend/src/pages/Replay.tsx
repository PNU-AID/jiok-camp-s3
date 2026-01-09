import { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'

export default function Replay() {
  const { gameId } = useParams<{ gameId: string }>()
  const [replayContent, setReplayContent] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    if (gameId) {
      loadReplay(gameId)
    }
  }, [gameId])

  const loadReplay = async (id: string) => {
    try {
      const response = await fetch(`/api/replays/${id}`, {
        credentials: 'include',
      })

      if (response.ok) {
        const text = await response.text()
        setReplayContent(text)
      } else {
        setError('리플레이를 불러오지 못했습니다.')
      }
    } catch (err) {
      setError('리플레이를 불러오지 못했습니다: ' + (err as Error).message)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div>로딩 중...</div>
  }

  if (error) {
    return <div className="error">{error}</div>
  }

  return (
    <div className="replay-page">
      <h1>리플레이: Game {gameId}</h1>

      <div className="card">
        <div className="card-header">replay.jsonl</div>
        <div className="card-body">
          <pre className="replay-content">{replayContent}</pre>
        </div>
      </div>
    </div>
  )
}
