import { useState, useRef, useEffect } from 'react'
import { useWebSocket } from '../services/websocket'
import './VoiceConsultation.css'

function VoiceConsultation() {
  const [isRecording, setIsRecording] = useState(false)
  const [messages, setMessages] = useState([])
  const [status, setStatus] = useState('준비')

  const mediaRecorderRef = useRef(null)
  const audioChunksRef = useRef([])
  const audioContextRef = useRef(null)
  const audioPlayerRef = useRef(null)

  const { sendAudio, lastMessage, connectionStatus } = useWebSocket(
    'ws://localhost:8000/ws/conversation'
  )

  // WebSocket 메시지 처리
  useEffect(() => {
    if (lastMessage) {
      handleWebSocketMessage(lastMessage)
    }
  }, [lastMessage])

  const handleWebSocketMessage = (message) => {
    const data = JSON.parse(message.data)

    switch (data.type) {
      case 'connection':
        setStatus(data.message)
        break

      case 'status':
        setStatus(data.message)
        break

      case 'transcription':
        setMessages(prev => [...prev, {
          type: 'user',
          text: data.text,
          timestamp: new Date()
        }])
        break

      case 'response':
        setMessages(prev => [...prev, {
          type: 'assistant',
          text: data.text,
          timestamp: new Date()
        }])
        break

      case 'error':
        setStatus('오류: ' + data.message)
        break

      default:
        console.log('Unknown message type:', data.type)
    }
  }

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })

      mediaRecorderRef.current = new MediaRecorder(stream)
      audioChunksRef.current = []

      mediaRecorderRef.current.ondataavailable = (event) => {
        audioChunksRef.current.push(event.data)
      }

      mediaRecorderRef.current.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' })
        const audioBuffer = await audioBlob.arrayBuffer()
        sendAudio(audioBuffer)

        stream.getTracks().forEach(track => track.stop())
      }

      mediaRecorderRef.current.start()
      setIsRecording(true)
      setStatus('녹음 중...')
    } catch (error) {
      console.error('Error starting recording:', error)
      setStatus('마이크 접근 오류')
    }
  }

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop()
      setIsRecording(false)
      setStatus('처리 중...')
    }
  }

  const clearMessages = () => {
    setMessages([])
    setStatus('준비')
  }

  return (
    <div className="voice-consultation">
      <div className="consultation-container">
        <div className="status-bar">
          <span className={`status-indicator ${connectionStatus}`}></span>
          <span className="status-text">{status}</span>
        </div>

        <div className="messages-container">
          {messages.length === 0 ? (
            <div className="empty-state">
              <p>대화를 시작하려면 녹음 버튼을 누르세요</p>
            </div>
          ) : (
            messages.map((msg, idx) => (
              <div key={idx} className={`message ${msg.type}`}>
                <div className="message-content">
                  <p>{msg.text}</p>
                  <span className="timestamp">
                    {msg.timestamp.toLocaleTimeString()}
                  </span>
                </div>
              </div>
            ))
          )}
        </div>

        <div className="controls">
          <button
            className={`record-button ${isRecording ? 'recording' : ''}`}
            onClick={isRecording ? stopRecording : startRecording}
            disabled={connectionStatus !== 'connected'}
          >
            {isRecording ? '■ 중지' : '● 녹음'}
          </button>

          <button
            className="clear-button"
            onClick={clearMessages}
            disabled={messages.length === 0}
          >
            대화 초기화
          </button>
        </div>
      </div>
    </div>
  )
}

export default VoiceConsultation
