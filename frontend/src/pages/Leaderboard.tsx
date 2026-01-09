import { useState, useEffect } from 'react'
import Card from '../components/Card'
import Table from '../components/Table'
import { getLeaderboard, type LeaderboardEntry } from '../api/leaderboard'

export default function Leaderboard() {
  const [entries, setEntries] = useState<LeaderboardEntry[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadLeaderboard()
  }, [])

  const loadLeaderboard = async () => {
    try {
      const data = await getLeaderboard()
      setEntries(data)
    } catch (err) {
      console.error('Failed to load leaderboard:', err)
    } finally {
      setLoading(false)
    }
  }

  const columns = [
    { key: 'rank', label: '순위' },
    { key: 'display_name', label: '이름' },
    { key: 'score', label: '점수' },
    { key: 'wins', label: '승' },
    { key: 'losses', label: '패' },
    { key: 'draws', label: '무' },
    { key: 'total_games', label: '총 게임' },
    { key: 'language', label: '언어' },
  ]

  return (
    <div className="leaderboard-page">
      <h1>리더보드</h1>

      <Card title="순위">
        {loading ? (
          <p>로딩 중...</p>
        ) : (
          <Table columns={columns} data={entries} />
        )}
      </Card>
    </div>
  )
}

