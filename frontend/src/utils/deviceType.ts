import dog from '@/assets/dog_bot.png'
import drone from '@/assets/drone.png'
import humanoid from '@/assets/humaniod_bot.png'
import car from '@/assets/auto_car.png'
import { DEVICE_TYPE_LABELS } from '@/config/constants'
import type { DeviceType } from '@/types/device'

export function deviceTypeLabel(type: DeviceType | string): string {
  return DEVICE_TYPE_LABELS[type as DeviceType] || type
}

export function deviceImage(type: DeviceType | string): string {
  return ({ DOG: dog, DRONE: drone, HUMANOID: humanoid, AUTO_CAR: car } as Record<string, string>)[type] || dog
}

