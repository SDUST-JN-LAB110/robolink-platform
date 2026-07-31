import { computed } from 'vue'

export function useTableHeight(offset = 250) {
  return computed(() => Math.max(320, window.innerHeight - offset))
}

