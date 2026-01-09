import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { login } from '../api/auth'
import { setAuthToken } from '../app/auth'
import Card from '../components/Card'

export default function Login() {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')

    try {
      const response = await login({ username, password })
      setAuthToken(response.token)
      navigate('/dashboard')
    } catch (err) {
      setError('로그인 실패: ' + (err as Error).message)
    }
  }

  return (
    <div className="login-page">
      <Card title="로그인">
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
      </Card>
    </div>
  )
}

