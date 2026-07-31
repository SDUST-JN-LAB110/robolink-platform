import dayjs from 'dayjs'

export function formatTime(value?: string | Date | null): string {
  return value ? dayjs(value).format('YYYY-MM-DD HH:mm:ss') : '未处置'
}

