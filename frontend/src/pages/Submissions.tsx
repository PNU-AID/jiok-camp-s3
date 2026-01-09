import { useState, useEffect } from 'react'
import Card from '../components/Card'
import UploadBox from '../components/UploadBox'
import Table from '../components/Table'
import { getSubmissions, selectMainSubmission, type Submission } from '../api/submissions'

export default function Submissions() {
  const [submissions, setSubmissions] = useState<Submission[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadSubmissions()
  }, [])

  const loadSubmissions = async () => {
    try {
      const data = await getSubmissions()
      setSubmissions(data)
    } catch (err) {
      console.error('Failed to load submissions:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleSelectMain = async (id: string) => {
    try {
      await selectMainSubmission(id)
      await loadSubmissions()
    } catch (err) {
      console.error('Failed to select main:', err)
    }
  }

  const columns = [
    { key: 'id', label: 'ID' },
    { key: 'filename', label: '파일명' },
    { key: 'language', label: '언어' },
    { key: 'status', label: '상태' },
    { key: 'score', label: '점수' },
    { key: 'rank', label: '순위' },
    { key: 'created_at', label: '제출 시각' },
    { key: 'is_main', label: '메인' },
  ]

  return (
    <div className="submissions-page">
      <h1>제출 관리</h1>

      <Card title="코드 제출">
        <UploadBox onUploadSuccess={loadSubmissions} />
      </Card>

      <Card title="제출 기록">
        {loading ? (
          <p>로딩 중...</p>
        ) : (
          <Table
            columns={columns}
            data={submissions}
            onRowClick={(row) => console.log('Clicked:', row)}
          />
        )}
      </Card>
    </div>
  )
}

