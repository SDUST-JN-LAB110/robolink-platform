import { onBeforeUnmount, ref } from 'vue'
import type { PlaybackConfig } from '@/types/stream'

export function useStreamPlayer() {
  const error = ref('')
  let pc: RTCPeerConnection | null = null
  let whepResourceUrl: string | null = null
  const close = () => {
    if (whepResourceUrl) {
      fetch(whepResourceUrl, { method: 'DELETE' }).catch(() => undefined)
      whepResourceUrl = null
    }
    pc?.getSenders().forEach((sender) => sender.track?.stop())
    pc?.getReceivers().forEach((receiver) => receiver.track?.stop())
    pc?.close()
    pc = null
  }
  const waitForIceGatheringComplete = (connection: RTCPeerConnection) =>
    new Promise<void>((resolve) => {
      if (connection.iceGatheringState === 'complete') {
        resolve()
        return
      }
      const timeout = window.setTimeout(() => {
        connection.removeEventListener('icegatheringstatechange', onStateChange)
        resolve()
      }, 3000)
      const onStateChange = () => {
        if (connection.iceGatheringState === 'complete') {
          window.clearTimeout(timeout)
          connection.removeEventListener('icegatheringstatechange', onStateChange)
          resolve()
        }
      }
      connection.addEventListener('icegatheringstatechange', onStateChange)
    })
  const playWebrtc = async (video: HTMLVideoElement, config: PlaybackConfig) => {
    close()
    error.value = ''
    pc = new RTCPeerConnection()
    pc.addTransceiver('video', { direction: 'recvonly' })
    pc.ontrack = (event) => {
      video.srcObject = event.streams[0]
      void video.play()
    }
    const offer = await pc.createOffer()
    await pc.setLocalDescription(offer)
    await waitForIceGatheringComplete(pc)
    const headers: Record<string, string> = { 'Content-Type': 'application/sdp', Accept: 'application/sdp' }
    if (config.username || config.password) headers.Authorization = `Basic ${btoa(`${config.username || ''}:${config.password || ''}`)}`
    const response = await fetch(config.url, { method: 'POST', headers, body: pc.localDescription?.sdp || offer.sdp || '' })
    if (!response.ok) throw new Error('WebRTC 连接失败')
    whepResourceUrl = response.headers.get('Location')
      ? new URL(response.headers.get('Location') || '', config.url).toString()
      : null
    await pc.setRemoteDescription({ type: 'answer', sdp: await response.text() })
  }
  onBeforeUnmount(close)
  return { error, close, playWebrtc }
}
