export type Severity = 'HIGH' | 'MEDIUM' | 'LOW'

export interface AlertEvent {
  id: number
  event_name: string
  severity: Severity
  occurred_at: string
  reporting_device_id?: number
  reporting_device_name?: string
  location_text?: string
}

export interface AssignmentState {
  event_id: number
  event_name: string
  assigned_device_id?: number
  assigned_device_name?: string
  assigned_device_type?: string
  assignment_status: string
  assigned_at?: string
  processed_at?: string
}

