export interface MonitorChannel {
  id: number
  monitor_name: string
  webrtc_url: string
  tags: string[]
  has_username: boolean
  has_password: boolean
  username_status: string
  password_status: string
  created_at?: string
  updated_at?: string
}

