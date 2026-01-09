import { useParams } from 'react-router-dom'
import Card from '../components/Card'

export default function Docs() {
  const { slug } = useParams<{ slug: string }>()

  return (
    <div className="docs-page">
      <h1>문서: {slug}</h1>

      <Card title="문서 내용">
        <div className="docs-content">
          <p>TODO: 문서 내용 로드 ({slug})</p>
          <p>
            문서는 <code>docs/</code> 폴더에서 마크다운 파일을 가져와 렌더링합니다.
          </p>
        </div>
      </Card>
    </div>
  )
}

