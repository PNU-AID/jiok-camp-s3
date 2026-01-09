import Card from '../components/Card'

export default function Dashboard() {
  return (
    <div className="dashboard">
      <h1>대시보드</h1>
      
      <div className="dashboard-grid">
        <Card title="내 순위">
          <div className="stat">
            <div className="stat-value">5위</div>
            <div className="stat-label">리더보드</div>
          </div>
        </Card>

        <Card title="제출 현황">
          <div className="stat">
            <div className="stat-value">12회</div>
            <div className="stat-label">총 제출</div>
          </div>
        </Card>

        <Card title="전적">
          <div className="stat">
            <div className="stat-value">15승 3패</div>
            <div className="stat-label">승률 83.3%</div>
          </div>
        </Card>

        <Card title="점수">
          <div className="stat">
            <div className="stat-value">1250.5</div>
            <div className="stat-label">현재 점수</div>
          </div>
        </Card>
      </div>

      <Card title="최근 경기">
        <p>최근 경기 목록 (TODO)</p>
      </Card>
    </div>
  )
}

