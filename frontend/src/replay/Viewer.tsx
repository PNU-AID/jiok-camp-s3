import { useState, useEffect } from 'react'
import type { ReplayEvent } from './types'

interface ViewerProps {
  events: ReplayEvent[]
}

export default function Viewer({ events }: ViewerProps) {
  const [currentTurn, setCurrentTurn] = useState(0)
  const [maxTurn, setMaxTurn] = useState(0)
  const [playing, setPlaying] = useState(false)

  useEffect(() => {
    // 최대 턴 수 계산
    const gameEndEvent = events.find((e) => e.event === 'GAME_END')
    if (gameEndEvent && 'total_turns' in gameEndEvent) {
      setMaxTurn(gameEndEvent.total_turns as number)
    }
  }, [events])

  useEffect(() => {
    if (!playing) return

    const interval = setInterval(() => {
      setCurrentTurn((prev) => {
        if (prev >= maxTurn) {
          setPlaying(false)
          return prev
        }
        return prev + 1
      })
    }, 500) // 0.5초마다 턴 진행

    return () => clearInterval(interval)
  }, [playing, maxTurn])

  const handlePlayPause = () => {
    setPlaying(!playing)
  }

  const handleReset = () => {
    setCurrentTurn(0)
    setPlaying(false)
  }

  // TODO: 실제 캔버스 렌더링
  return (
    <div className="replay-viewer">
      <div className="viewer-canvas">
        <div className="canvas-placeholder">
          <p>리플레이 뷰어 (TODO: 캔버스 렌더링)</p>
          <p>현재 턴: {currentTurn} / {maxTurn}</p>
          <p>이벤트 수: {events.length}</p>
        </div>
      </div>

      <div className="viewer-controls">
        <button onClick={handleReset} className="btn">
          처음으로
        </button>
        <button onClick={handlePlayPause} className="btn btn-primary">
          {playing ? '일시정지' : '재생'}
        </button>
        <input
          type="range"
          min="0"
          max={maxTurn}
          value={currentTurn}
          onChange={(e) => setCurrentTurn(parseInt(e.target.value))}
          className="turn-slider"
        />
        <span className="turn-display">
          턴 {currentTurn} / {maxTurn}
        </span>
      </div>
    </div>
  )
}

