import { useState } from 'react'
import RealtimeVoiceConsultation from './components/RealtimeVoiceConsultation'
import DocumentManager from './components/DocumentManager'
import './App.css'

function App() {
  const [activeTab, setActiveTab] = useState('consultation')

  return (
    <div className="App">
      <header className="App-header">
        <h1>🏦 AICC 은행 상담 시스템</h1>
        <p style={{ fontSize: '0.9rem', marginTop: '0.5rem', opacity: 0.9 }}>
          OpenAI Realtime API + RAG 기반 실시간 음성 상담
        </p>
        <div className="tab-navigation">
          <button
            className={`tab-button ${activeTab === 'consultation' ? 'active' : ''}`}
            onClick={() => setActiveTab('consultation')}
          >
            💬 상담하기
          </button>
          <button
            className={`tab-button ${activeTab === 'documents' ? 'active' : ''}`}
            onClick={() => setActiveTab('documents')}
          >
            📚 문서 관리
          </button>
        </div>
      </header>
      <main>
        {activeTab === 'consultation' ? (
          <RealtimeVoiceConsultation />
        ) : (
          <DocumentManager />
        )}
      </main>
    </div>
  )
}

export default App
