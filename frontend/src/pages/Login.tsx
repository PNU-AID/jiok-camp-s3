import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

export default function Login() {
  const [username, setUsername] = useState('admin')
  const [password, setPassword] = useState('admin')
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')

    try {
      const formData = new URLSearchParams()
      formData.append('username', username)
      formData.append('password', password)

      const loginResponse = await fetch('/api/auth/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: formData.toString(),
        credentials: 'include',
      })

      if (!loginResponse.ok) {
        throw new Error('로그인 실패')
      }

      // 쿠키가 설정되었는지 확인
      const meResponse = await fetch('/api/auth/me', {
        method: 'GET',
        credentials: 'include',
      })

      if (!meResponse.ok) {
        throw new Error('인증 확인 실패')
      }

      // 쿠키가 제대로 설정되었으므로 리다이렉트
      navigate('/dashboard')
    } catch (err) {
      setError('로그인 실패: ' + (err as Error).message)
    }
  }

  return (
    <div className="login-page">
      <div className="card">
        <h1>로그인</h1>
        <form onSubmit={handleSubmit} className="login-form">
          <div className="form-group">
            <label>사용자명</label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </div>
          <div className="form-group">
            <label>비밀번호</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>
          {error && <div className="error">{error}</div>}
          <button type="submit" className="btn btn-primary">
            로그인
          </button>
        </form>
      </div>
    </div>
  )
}
