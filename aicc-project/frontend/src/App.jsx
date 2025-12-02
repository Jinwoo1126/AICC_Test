import { useState, useEffect } from 'react'
import RealtimeVoiceConsultation from './components/RealtimeVoiceConsultation'
import './App.css'

function App() {
  return (
    <div className="App">
      <header className="App-header">
        <h1>AICC - AI 실시간 상담 시스템</h1>
        <p style={{ fontSize: '0.9rem', marginTop: '0.5rem', opacity: 0.9 }}>
          OpenAI Realtime API 기반
        </p>
      </header>
      <main>
        <RealtimeVoiceConsultation />
      </main>
    </div>
  )
}

export default App
