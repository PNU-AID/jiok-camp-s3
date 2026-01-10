import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'

interface Game {
  id: number
  submission_id: number
  result: string
  turns: number
  created_at: string
}

export default function Dashboard() {
  const [games, setGames] = useState<Game[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadGames()
  }, [])

  const loadGames = async () => {
    try {
      const response = await fetch('/api/games', {
        method: 'GET',
        credentials: 'include',
        headers: {
          'Accept': 'application/json',
        },
      })
      
      if (response.ok) {
        const data = await response.json()
        setGames(data)
      } else if (response.status === 401) {
        console.error('Not authenticated - redirecting to login')
        window.location.href = '/login'
      }
    } catch (err) {
      console.error('Failed to load games:', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="dashboard">
      <h1>대시보드</h1>

      <div className="card">
        <div className="card-header">최근 게임</div>
        <div className="card-body">
          {loading ? (
            <p>로딩 중...</p>
          ) : games.length === 0 ? (
            <p>아직 게임이 없습니다. 먼저 제출을 해보세요!</p>
          ) : (
            <table className="table">
              <thead>
                <tr>
                  <th>게임 ID</th>
                  <th>제출 ID</th>
                  <th>결과</th>
                  <th>턴 수</th>
                  <th>생성 시각</th>
                  <th>액션</th>
                </tr>
              </thead>
              <tbody>
                {games.map((game) => (
                  <tr key={game.id}>
                    <td>{game.id}</td>
                    <td>{game.submission_id}</td>
                    <td>
                      <span className={`badge badge-${game.result.toLowerCase()}`}>
                        {game.result}
                      </span>
                    </td>
                    <td>{game.turns}</td>
                    <td>{new Date(game.created_at).toLocaleString()}</td>
                    <td>
                      <Link to={`/replay/${game.id}`} className="btn btn-sm">
                        리플레이 보기
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>

      <div className="actions">
        <Link to="/submissions" className="btn btn-primary">
          제출 페이지로 이동
        </Link>
      </div>
    </div>
  )
}
