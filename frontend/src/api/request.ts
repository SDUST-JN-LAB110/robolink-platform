import axios from 'axios'
import { message } from 'ant-design-vue'
import router from '@/router'
import { useAuthStore } from '@/stores/auth'

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 12000,
})

request.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

request.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const status = error.response?.status
    const text = error.response?.data?.message || '请求失败'
    if (status === 401) {
      useAuthStore().logout()
      router.replace('/login')
    } else if (status !== 404) {
      message.error(text)
    }
    return Promise.reject(error)
  },
)

export async function download(url: string, filename: string) {
  const response = await request.get<Blob>(url, { responseType: 'blob' })
  const blob = response instanceof Blob ? response : new Blob([response as unknown as BlobPart])
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = filename
  link.click()
  URL.revokeObjectURL(link.href)
}

export default request
