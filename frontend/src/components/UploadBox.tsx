import { useState } from 'react'
import { submitCode } from '../api/submissions'

interface UploadBoxProps {
  onUploadSuccess?: () => void
}

export default function UploadBox({ onUploadSuccess }: UploadBoxProps) {
  const [file, setFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [message, setMessage] = useState('')

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0]
    if (selectedFile) {
      // 파일명 검증
      if (selectedFile.name !== 'main.py' && selectedFile.name !== 'main.cpp') {
        setMessage('파일명은 main.py 또는 main.cpp여야 합니다.')
        return
      }
      setFile(selectedFile)
      setMessage('')
    }
  }

  const handleUpload = async () => {
    if (!file) {
      setMessage('파일을 선택해주세요.')
      return
    }

    setUploading(true)
    setMessage('')

    try {
      await submitCode(file)
      setMessage('업로드 성공!')
      setFile(null)
      onUploadSuccess?.()
    } catch (err) {
      setMessage('업로드 실패: ' + (err as Error).message)
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="upload-box">
      <div className="file-input-wrapper">
        <input
          type="file"
          accept=".py,.cpp"
          onChange={handleFileChange}
          disabled={uploading}
        />
        {file && <div className="file-name">선택된 파일: {file.name}</div>}
      </div>

      <button
        onClick={handleUpload}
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
    </div>
  )
}

