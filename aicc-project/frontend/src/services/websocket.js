import { useState, useEffect, useRef } from 'react'

export function useWebSocket(url) {
  const [lastMessage, setLastMessage] = useState(null)
  const [connectionStatus, setConnectionStatus] = useState('disconnected')
  const wsRef = useRef(null)
  const reconnectTimeoutRef = useRef(null)

  useEffect(() => {
    connect()

    return () => {
      if (wsRef.current) {
        wsRef.current.close()
      }
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current)
      }
    }
  }, [url])

  const connect = () => {
    try {
      wsRef.current = new WebSocket(url)

      wsRef.current.onopen = () => {
        console.log('WebSocket Connected')
        setConnectionStatus('connected')
      }

      wsRef.current.onmessage = (event) => {
        if (event.data instanceof Blob) {
          // 바이너리 데이터 (오디오) 처리
          handleAudioData(event.data)
        } else {
          // 텍스트 메시지 처리
          setLastMessage(event)
        }
      }

      wsRef.current.onerror = (error) => {
        console.error('WebSocket Error:', error)
        setConnectionStatus('error')
      }

      wsRef.current.onclose = () => {
        console.log('WebSocket Disconnected')
        setConnectionStatus('disconnected')

        // 자동 재연결 (5초 후)
        reconnectTimeoutRef.current = setTimeout(() => {
          console.log('Attempting to reconnect...')
          connect()
        }, 5000)
      }
    } catch (error) {
      console.error('Connection Error:', error)
      setConnectionStatus('error')
    }
  }

  const handleAudioData = async (audioBlob) => {
    try {
      // Blob을 ArrayBuffer로 변환
      const arrayBuffer = await audioBlob.arrayBuffer()

      // Web Audio API로 재생
      const audioContext = new (window.AudioContext || window.webkitAudioContext)()
      const audioBuffer = await audioContext.decodeAudioData(arrayBuffer)

      const source = audioContext.createBufferSource()
      source.buffer = audioBuffer
      source.connect(audioContext.destination)
      source.start(0)

      console.log('Audio playback started')
    } catch (error) {
      console.error('Audio playback error:', error)
    }
  }

  const sendAudio = (audioData) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(audioData)
    } else {
      console.error('WebSocket is not connected')
    }
  }

  const sendMessage = (message) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message))
    } else {
      console.error('WebSocket is not connected')
    }
  }

  return {
    lastMessage,
    connectionStatus,
    sendAudio,
    sendMessage,
  }
}
