import { useState, useEffect } from 'react'
import Card from '../components/Card'

export default function Me() {
  const [profile, setProfile] = useState({
    username: 'user1',
    email: 'user1@example.com',
    display_name: 'User One',
    total_submissions: 5,
    best_rank: 3,
  })

  return (
    <div className="me-page">
      <h1>마이페이지</h1>

      <Card title="프로필">
        <div className="profile-info">
          <div className="profile-item">
            <label>사용자명</label>
            <div>{profile.username}</div>
          </div>
          <div className="profile-item">
            <label>이메일</label>
            <div>{profile.email}</div>
          </div>
          <div className="profile-item">
            <label>표시 이름</label>
            <input
              type="text"
              value={profile.display_name}
              onChange={(e) =>
                setProfile({ ...profile, display_name: e.target.value })
              }
            />
          </div>
        </div>
        <button className="btn btn-primary">저장</button>
      </Card>

      <Card title="통계">
        <div className="stats-grid">
          <div className="stat-item">
            <div className="stat-label">총 제출</div>
            <div className="stat-value">{profile.total_submissions}회</div>
          </div>
          <div className="stat-item">
            <div className="stat-label">최고 순위</div>
            <div className="stat-value">{profile.best_rank}위</div>
          </div>
        </div>
      </Card>
    </div>
  )
}

