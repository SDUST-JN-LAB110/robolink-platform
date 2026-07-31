export type DeviceType = 'DOG' | 'DRONE' | 'HUMANOID' | 'AUTO_CAR'

export interface Device {
  id: number
  device_name: string
  device_type: DeviceType
  device_ip: string
  stream_count: number
  created_at?: string
  updated_at?: string
  streams?: DeviceStream[]
}

export interface DevicePayload {
  device_name: string
  device_type: DeviceType
  device_ip: string
  streams: DeviceStreamPayload[]
}

export interface DeviceStreamPayload {
  id?: number
  stream_type: import('./stream').StreamType
  protocol: import('./stream').ProtocolType
  url_template: string
  username?: string | null
  password?: string | null
  clear_password?: boolean
}

export interface DeviceStream {
  id: number
  device_id: number
  stream_type: import('./stream').StreamType
  protocol: import('./stream').ProtocolType
  url_template: string
  resolved_url: string
  has_username: boolean
  has_password: boolean
  username_status: string
  password_status: string
}

