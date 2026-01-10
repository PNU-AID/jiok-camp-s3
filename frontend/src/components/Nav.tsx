import { Link, useNavigate } from 'react-router-dom'

export default function Nav() {
  const navigate = useNavigate()

  const handleLogout = async () => {
    try {
      await fetch('/api/auth/logout', {
        method: 'POST',
        credentials: 'include',
      })
      navigate('/login')
    } catch (err) {
      console.error('Logout failed:', err)
      navigate('/login')
    }
  }

  return (
    <nav className="nav">
      <div className="nav-brand">
        <Link to="/">AI Game Contest (MVP)</Link>
      </div>
      <ul className="nav-links">
        <li>
          <Link to="/dashboard">대시보드</Link>
        </li>
        <li>
          <Link to="/submissions">제출</Link>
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

