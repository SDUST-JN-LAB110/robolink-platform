export type StreamType = 'RGB' | 'INFRARED' | 'DEPTH' | 'RADAR'
export type ProtocolType = 'HTTP' | 'WEBRTC'

export interface PlaybackConfig {
  url: string
  protocol: ProtocolType
  username?: string | null
  password?: string | null
  has_auth: boolean
}

