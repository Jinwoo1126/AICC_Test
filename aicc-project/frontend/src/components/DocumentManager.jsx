import { useState, useEffect } from 'react'
import './DocumentManager.css'

function DocumentManager() {
  const [documents, setDocuments] = useState([])
  const [uploading, setUploading] = useState(false)
  const [message, setMessage] = useState('')

  useEffect(() => {
    loadDocuments()
  }, [])

  const loadDocuments = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/documents')
      const data = await response.json()
      setDocuments(data.documents || [])
    } catch (error) {
      console.error('Failed to load documents:', error)
      setMessage('문서 목록을 불러오는데 실패했습니다.')
    }
  }

  const handleFileUpload = async (event) => {
    const file = event.target.files[0]
    if (!file) return

    setUploading(true)
    setMessage('')

    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await fetch('http://localhost:8000/api/documents/upload', {
        method: 'POST',
        body: formData
      })

      if (response.ok) {
        setMessage(`✅ ${file.name} 업로드 성공`)
        loadDocuments()
      } else {
        setMessage(`❌ 업로드 실패: ${response.statusText}`)
      }
    } catch (error) {
      console.error('Upload error:', error)
      setMessage('❌ 업로드 중 오류가 발생했습니다.')
    } finally {
      setUploading(false)
      event.target.value = ''
    }
  }

  const handleDelete = async (docId) => {
    if (!confirm('이 문서를 삭제하시겠습니까?')) return

    try {
      const response = await fetch(`http://localhost:8000/api/documents/${docId}`, {
        method: 'DELETE'
      })

      if (response.ok) {
        setMessage('✅ 문서가 삭제되었습니다.')
        loadDocuments()
      } else {
        setMessage('❌ 삭제 실패')
      }
    } catch (error) {
      console.error('Delete error:', error)
      setMessage('❌ 삭제 중 오류가 발생했습니다.')
    }
  }

  return (
    <div className="document-manager">
      <div className="manager-header">
        <h2>📚 지식 베이스 관리</h2>
        <p>은행 상담에 사용될 문서를 업로드하고 관리합니다</p>
      </div>

      <div className="upload-section">
        <label htmlFor="file-upload" className="upload-button">
          {uploading ? '업로드 중...' : '📄 문서 업로드'}
        </label>
        <input
          id="file-upload"
          type="file"
          accept=".txt,.pdf,.docx"
          onChange={handleFileUpload}
          disabled={uploading}
          style={{ display: 'none' }}
        />
        {message && <p className="message">{message}</p>}
      </div>

      <div className="documents-list">
        <h3>저장된 문서 ({documents.length}개)</h3>
        {documents.length === 0 ? (
          <p className="empty-message">저장된 문서가 없습니다.</p>
        ) : (
          <ul>
            {documents.map((doc) => (
              <li key={doc.id} className="document-item">
                <div className="doc-info">
                  <span className="doc-name">
                    {doc.metadata?.filename || doc.id}
                  </span>
                  {doc.metadata?.category && (
                    <span className="doc-category">{doc.metadata.category}</span>
                  )}
                </div>
                <button
                  className="delete-button"
                  onClick={() => handleDelete(doc.id)}
                >
                  🗑️ 삭제
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}

export default DocumentManager
