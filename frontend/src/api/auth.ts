import request from './request'
import type { LoginResponse, UserInfo } from '@/types/auth'

export const loginApi = (username: string, password: string) =>
  request.post<unknown, { data: LoginResponse }>('/auth/login', { username, password })

export const meApi = () => request.get<unknown, { data: UserInfo }>('/auth/me')

