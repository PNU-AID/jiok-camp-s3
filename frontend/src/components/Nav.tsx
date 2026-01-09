import { Link, useNavigate } from 'react-router-dom'
import { logout } from '../api/auth'

export default function Nav() {
  const navigate = useNavigate()

  const handleLogout = async () => {
    try {
      await logout()
      navigate('/login')
    } catch (err) {
      console.error('Logout failed:', err)
      navigate('/login')
    }
  }

  return (
    <nav className="nav">
      <div className="nav-brand">
        <Link to="/">AI Game Contest</Link>
      </div>
      <ul className="nav-links">
        <li>
          <Link to="/dashboard">대시보드</Link>
        </li>
        <li>
          <Link to="/submissions">제출</Link>
        </li>
        <li>
          <Link to="/leaderboard">리더보드</Link>
        </li>
        <li>
          <Link to="/me">마이페이지</Link>
        </li>
        <li>
          <Link to="/docs/problem">문서</Link>
        </li>
        <li>
          <button onClick={handleLogout} className="btn-link">
            로그아웃
          </button>
        </li>
      </ul>
    </nav>
  )
}

