import { onBeforeUnmount } from 'vue'

export function usePolling(task: () => void | Promise<void>, interval: number, pauseWhenHidden = true) {
  let timer: number | undefined
  const run = async () => {
    if (pauseWhenHidden && document.hidden) return
    await task()
  }
  const start = () => {
    stop()
    void run()
    timer = window.setInterval(run, interval)
  }
  const stop = () => {
    if (timer) window.clearInterval(timer)
    timer = undefined
  }
  const visibility = () => {
    if (!document.hidden) void run()
  }
  document.addEventListener('visibilitychange', visibility)
  onBeforeUnmount(() => {
    stop()
    document.removeEventListener('visibilitychange', visibility)
  })
  return { start, stop }
}

