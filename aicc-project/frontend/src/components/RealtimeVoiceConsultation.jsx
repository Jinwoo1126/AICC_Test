import { useState, useRef, useEffect } from 'react'
import './VoiceConsultation.css'

function RealtimeVoiceConsultation() {
  const [isConnected, setIsConnected] = useState(false)
  const [isSessionActive, setIsSessionActive] = useState(false)
  const [messages, setMessages] = useState([])
  const [status, setStatus] = useState('준비')

  const wsRef = useRef(null)
  const audioContextRef = useRef(null)
  const mediaStreamRef = useRef(null)
  const audioWorkletNodeRef = useRef(null)
  const audioQueueRef = useRef([])
  const isPlayingRef = useRef(false)

  useEffect(() => {
    return () => {
      stopSession()
    }
  }, [])

  const startSession = async () => {
    try {
      // WebSocket 연결
      wsRef.current = new WebSocket('ws://localhost:8000/ws/realtime')

      wsRef.current.onopen = async () => {
        console.log('Connected to Realtime API')
        setIsConnected(true)
        setStatus('연결 완료')

        // 마이크 시작
        await startMicrophone()
      }

      wsRef.current.onmessage = (event) => {
        const data = JSON.parse(event.data)
        handleServerMessage(data)
      }

      wsRef.current.onerror = (error) => {
        console.error('WebSocket error:', error)
        setStatus('연결 오류')
      }

      wsRef.current.onclose = () => {
        console.log('Disconnected')
        setIsConnected(false)
        setIsSessionActive(false)
        setStatus('연결 끊김')
      }

    } catch (error) {
      console.error('Session start error:', error)
      setStatus('세션 시작 실패')
    }
  }

  const startMicrophone = async () => {
    try {
      // 마이크 접근
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          channelCount: 1,
          sampleRate: 24000,
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true
        }
      })
      mediaStreamRef.current = stream

      // AudioContext 생성 (24kHz)
      audioContextRef.current = new AudioContext({ sampleRate: 24000 })
      const source = audioContextRef.current.createMediaStreamSource(stream)

      // AudioWorklet 대신 ScriptProcessor 사용 (호환성)
      const processor = audioContextRef.current.createScriptProcessor(2048, 1, 1)

      processor.onaudioprocess = (e) => {
        if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return

        const inputData = e.inputBuffer.getChannelData(0)

        // Float32 -> Int16 변환 (PCM16)
        const pcm16 = new Int16Array(inputData.length)
        for (let i = 0; i < inputData.length; i++) {
          const s = Math.max(-1, Math.min(1, inputData[i]))
          pcm16[i] = s < 0 ? s * 0x8000 : s * 0x7FFF
        }

        // Base64 인코딩
        const uint8Array = new Uint8Array(pcm16.buffer)
        let binary = ''
        for (let i = 0; i < uint8Array.length; i++) {
          binary += String.fromCharCode(uint8Array[i])
        }
        const base64 = btoa(binary)

        // 서버로 전송
        wsRef.current.send(JSON.stringify({
          type: 'input_audio_buffer.append',
          audio: base64
        }))
      }

      source.connect(processor)
      processor.connect(audioContextRef.current.destination)

      setIsSessionActive(true)
      setStatus('대화 가능 - 말씀하세요')

    } catch (error) {
      console.error('Microphone error:', error)
      setStatus('마이크 접근 실패')
    }
  }

  const stopSession = () => {
    if (mediaStreamRef.current) {
      mediaStreamRef.current.getTracks().forEach(track => track.stop())
    }
    if (audioContextRef.current) {
      audioContextRef.current.close()
    }
    if (wsRef.current) {
      wsRef.current.close()
    }
    setIsSessionActive(false)
    setIsConnected(false)
    audioQueueRef.current = []
    isPlayingRef.current = false
  }

  const handleServerMessage = (data) => {
    console.log('Server event:', data.type)

    switch (data.type) {
      case 'session.created':
      case 'session.updated':
        setStatus('세션 준비 완료')
        break

      case 'input_audio_buffer.speech_started':
        setStatus('🎤 듣는 중...')
        break

      case 'input_audio_buffer.speech_stopped':
        setStatus('🤔 생각 중...')
        break

      case 'conversation.item.input_audio_transcription.completed':
        // 사용자 발화 텍스트
        const userText = data.transcript
        if (userText) {
          setMessages(prev => [...prev, {
            type: 'user',
            text: userText,
            timestamp: new Date()
          }])
        }
        break

      case 'response.audio_transcript.delta':
        setStatus('💬 응답 중...')
        break

      case 'response.audio_transcript.done':
        // AI 응답 텍스트
        const assistantText = data.transcript
        if (assistantText) {
          setMessages(prev => {
            // 마지막 메시지가 assistant이고 비어있으면 업데이트
            const newMessages = [...prev]
            if (newMessages.length > 0 &&
                newMessages[newMessages.length - 1].type === 'assistant' &&
                !newMessages[newMessages.length - 1].text) {
              newMessages[newMessages.length - 1].text = assistantText
            } else {
              newMessages.push({
                type: 'assistant',
                text: assistantText,
                timestamp: new Date()
              })
            }
            return newMessages
          })
        }
        break

      case 'response.audio.delta':
        // 오디오 청크 큐에 추가
        if (data.delta) {
          audioQueueRef.current.push(data.delta)
          if (!isPlayingRef.current) {
            playAudioQueue()
          }
        }
        break

      case 'response.done':
        setStatus('대화 가능 - 말씀하세요')
        break

      case 'error':
        console.error('Server error:', data.error)
        setStatus('오류: ' + (data.error?.message || '알 수 없는 오류'))
        break
    }
  }

  const playAudioQueue = async () => {
    if (isPlayingRef.current || audioQueueRef.current.length === 0) return

    isPlayingRef.current = true

    while (audioQueueRef.current.length > 0) {
      const base64Audio = audioQueueRef.current.shift()
      await playAudioChunk(base64Audio)
    }

    isPlayingRef.current = false
  }

  const playAudioChunk = (base64Audio) => {
    return new Promise((resolve) => {
      try {
        if (!audioContextRef.current || audioContextRef.current.state === 'closed') {
          audioContextRef.current = new AudioContext({ sampleRate: 24000 })
        }

        // Base64 디코딩
        const binaryString = atob(base64Audio)
        const bytes = new Uint8Array(binaryString.length)
        for (let i = 0; i < binaryString.length; i++) {
          bytes[i] = binaryString.charCodeAt(i)
        }

        // Int16Array로 변환
        const int16Array = new Int16Array(bytes.buffer)

        // Float32Array로 정규화
        const float32Array = new Float32Array(int16Array.length)
        for (let i = 0; i < int16Array.length; i++) {
          float32Array[i] = int16Array[i] / 32768.0
        }

        // AudioBuffer 생성
        const audioBuffer = audioContextRef.current.createBuffer(
          1,
          float32Array.length,
          24000
        )
        audioBuffer.getChannelData(0).set(float32Array)

        // 재생
        const source = audioContextRef.current.createBufferSource()
        source.buffer = audioBuffer
        source.connect(audioContextRef.current.destination)
        source.onended = () => resolve()
        source.start()

      } catch (error) {
        console.error('Audio playback error:', error)
        resolve()
      }
    })
  }

  const clearMessages = () => {
    setMessages([])
  }

  return (
    <div className="voice-consultation">
      <div className="consultation-container">
        <div className="status-bar">
          <span className={`status-indicator ${isConnected ? 'connected' : ''}`}></span>
          <span className="status-text">{status}</span>
        </div>

        <div className="messages-container">
          {messages.length === 0 ? (
            <div className="empty-state">
              <p>세션을 시작하고 자유롭게 대화하세요</p>
              <p style={{ fontSize: '0.85rem', marginTop: '0.5rem', opacity: 0.7 }}>
                버튼 없이 자동으로 대화가 이어집니다
              </p>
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
          {!isSessionActive ? (
            <button
              className="record-button"
              onClick={startSession}
            >
              🎙️ 세션 시작
            </button>
          ) : (
            <>
              <button
                className="record-button recording"
                onClick={stopSession}
              >
                ⏹️ 세션 종료
              </button>
              <button
                className="clear-button"
                onClick={clearMessages}
                disabled={messages.length === 0}
              >
                대화 초기화
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  )
}

export default RealtimeVoiceConsultation
