export type Role = 'USER' | 'ADMIN'

export interface LoginResponse {
  access_token: string
  token_type: string
  role: Role
  username: string
}

export interface UserInfo {
  id: number
  username: string
  role: Role
}

