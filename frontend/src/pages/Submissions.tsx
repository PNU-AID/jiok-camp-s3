import { useState, useEffect } from 'react'

interface Submission {
  id: number
  filename: string
  language: string
  status: string
  created_at: string
}

export default function Submissions() {
  const [submissions, setSubmissions] = useState<Submission[]>([])
  const [language, setLanguage] = useState('python')
  const [file, setFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [message, setMessage] = useState('')

  useEffect(() => {
    loadSubmissions()
  }, [])

  const loadSubmissions = async () => {
    try {
      const response = await fetch('/api/submissions', {
        method: 'GET',
        credentials: 'include',
        headers: {
          'Accept': 'application/json',
        },
      })
      
      if (response.ok) {
        const data = await response.json()
        setSubmissions(data)
      } else if (response.status === 401) {
        console.error('Not authenticated - please login again')
        window.location.href = '/login'
      }
    } catch (err) {
      console.error('Failed to load submissions:', err)
    }
  }

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0]
    if (selectedFile) {
      // 파일명 검증
      if (language === 'python' && selectedFile.name !== 'main.py') {
        setMessage('Python 제출은 main.py만 가능합니다.')
        return
      }
      if (language === 'cpp' && selectedFile.name !== 'main.cpp') {
        setMessage('C++ 제출은 main.cpp만 가능합니다.')
        return
      }
      setFile(selectedFile)
      setMessage('')
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!file) {
      setMessage('파일을 선택해주세요.')
      return
    }

    setUploading(true)
    setMessage('')

    try {
      const formData = new FormData()
      formData.append('language', language)
      formData.append('file', file)

      const response = await fetch('/api/submissions', {
        method: 'POST',
        body: formData,
        credentials: 'include',
      })

      if (response.ok) {
        setMessage('업로드 성공! Job이 생성되었습니다.')
        setFile(null)
        await loadSubmissions()
      } else {
        throw new Error('업로드 실패')
      }
    } catch (err) {
      setMessage('업로드 실패: ' + (err as Error).message)
    } finally {
      setUploading(false)
    }
  }

  const handleSetMain = async (submissionId: number) => {
    try {
      const response = await fetch(
        `/api/submissions/${submissionId}/select-main`,
        {
          method: 'POST',
          credentials: 'include',
        }
      )

      if (response.ok) {
        alert('메인 제출이 설정되었습니다.')
      }
    } catch (err) {
      console.error('Failed to set main:', err)
    }
  }

  return (
    <div className="submissions-page">
      <h1>제출 관리</h1>

      <div className="card">
        <div className="card-header">코드 제출</div>
        <div className="card-body">
          <form onSubmit={handleSubmit} className="upload-form">
            <div className="form-group">
              <label>언어</label>
              <select value={language} onChange={(e) => setLanguage(e.target.value)}>
                <option value="python">Python (main.py)</option>
                <option value="cpp">C++ (main.cpp)</option>
              </select>
            </div>

            <div className="form-group">
              <label>파일</label>
              <input
                type="file"
                accept={language === 'python' ? '.py' : '.cpp'}
                onChange={handleFileChange}
                disabled={uploading}
              />
              {file && <div className="file-name">선택됨: {file.name}</div>}
            </div>

            <button
              type="submit"
              disabled={!file || uploading}
              className="btn btn-primary"
            >
              {uploading ? '업로드 중...' : '제출'}
            </button>

            {message && (
              <div className={message.includes('성공') ? 'success' : 'error'}>
                {message}
              </div>
            )}
          </form>
        </div>
      </div>

      <div className="card">
        <div className="card-header">제출 목록</div>
        <div className="card-body">
          {submissions.length === 0 ? (
            <p>제출이 없습니다.</p>
          ) : (
            <table className="table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>파일명</th>
                  <th>언어</th>
                  <th>상태</th>
                  <th>생성 시각</th>
                  <th>액션</th>
                </tr>
              </thead>
              <tbody>
                {submissions.map((sub) => (
                  <tr key={sub.id}>
                    <td>{sub.id}</td>
                    <td>{sub.filename}</td>
                    <td>{sub.language}</td>
                    <td>{sub.status}</td>
                    <td>{new Date(sub.created_at).toLocaleString()}</td>
                    <td>
                      <button
                        onClick={() => handleSetMain(sub.id)}
                        className="btn btn-sm"
                      >
                        메인 설정
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  )
}
