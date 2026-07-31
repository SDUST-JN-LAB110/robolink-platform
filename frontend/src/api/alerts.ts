import request from './request'
import type { AlertEvent, AssignmentState } from '@/types/alert'

export const getAlerts = (params: Record<string, unknown>) =>
  request.get<unknown, { data: { items: AlertEvent[]; total: number } }>('/alert_event_get', { params })

export const getAssignments = (params: Record<string, unknown>) =>
  request.get<unknown, { data: { items: AssignmentState[]; total: number } }>('/alert_event_assign_state', { params })

