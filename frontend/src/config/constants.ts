export const DEVICE_TYPE_LABELS = {
  DOG: '机械狗',
  DRONE: '无人机',
  HUMANOID: '人形机器人',
  AUTO_CAR: '无人车',
} as const

export const STREAM_TYPE_LABELS = {
  RGB: '原 RGB 视频流',
  INFRARED: '红外视频流',
  DEPTH: '深度视频流',
  RADAR: '雷达视频流',
} as const

export const STREAM_ORDER = ['RGB', 'INFRARED', 'DEPTH', 'RADAR'] as const

