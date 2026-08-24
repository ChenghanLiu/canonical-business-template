import { dashboardLabel, localeDate, statusLabel, t } from '../locales'

const safeBusinessMessages = [
  { pattern: /Resource is already booked|selected time slot/i, key: 'errors.booked' },
  { pattern: /End time must be after start time/i, key: 'errors.invalidTimeRange' }
]

const technicalPatterns = [
  /AxiosError/i,
  /Exception/i,
  /SQLException/i,
  /SQL syntax/i,
  /stack trace/i,
  /NullPointer/i,
  /Communications link failure/i,
  /org\.springframework/i,
  /java\./i,
  /com\.example/i
]

export function labelize(value: unknown) {
  return dashboardLabel(value)
}

export function statusDisplay(value: unknown) {
  return statusLabel(value)
}

export function statusTone(status: string) {
  const key = status?.toUpperCase()
  if (['ACTIVE', 'APPROVED', 'PAID', 'COMPLETED', 'RESOLVED', 'RECHARGE', 'REFUND', 'FULFILLED', 'VISIBLE', 'READ'].includes(key)) return 'success'
  if (['PENDING', 'PROCESSING', 'CREATED', 'OPEN', 'MAINTENANCE', 'OVERDUE', 'IN_PROGRESS', 'ISSUE_REPORTED', 'UNREAD'].includes(key)) return 'warning'
  if (['REJECTED', 'CANCELLED', 'INACTIVE', 'UNPAID', 'ERROR', 'HIDDEN', 'CLOSED'].includes(key)) return 'danger'
  return 'info'
}

export function money(value: unknown) {
  const amount = Number(value ?? 0)
  return new Intl.NumberFormat(undefined, { style: 'currency', currency: 'USD' }).format(Number.isFinite(amount) ? amount : 0)
}

export function shortDate(value: unknown) {
  return localeDate(value)
}

export function normalizeApiError(error: any) {
  const rawMessage = String(error?.message || error?.response?.data?.message || '')
  const statusFromMessage = Number(rawMessage.match(/status code (\d{3})/i)?.[1] || 0)
  const status = Number(error?.status || error?.response?.status || statusFromMessage || 0)
  const message = String(error?.message || error?.response?.data?.message || '')
  const code = String(error?.code || '')
  const business = safeBusinessMessages.find((entry) => entry.pattern.test(message))
  if (business) return t(business.key)
  if (statusFromMessage) return httpStatusMessage(status)
  if (/Forbidden/i.test(message)) return t('errors.forbidden')
  if (/Unauthorized/i.test(message)) return t('errors.unauthorized')
  if (code === 'ECONNABORTED' || /timeout/i.test(message)) return t('errors.timeout')
  if (!status && (error?.request || /Network Error|Failed to fetch/i.test(message))) return t('errors.network')
  if (technicalPatterns.some((pattern) => pattern.test(message))) return httpStatusMessage(status)
  if (status >= 400 && message && message.length < 180 && !technicalPatterns.some((pattern) => pattern.test(message))) {
    if (/Forbidden/i.test(message)) return t('errors.forbidden')
    if (/Unauthorized/i.test(message)) return t('errors.unauthorized')
    return message
  }
  return httpStatusMessage(status)
}

function httpStatusMessage(status: number) {
  if (status === 400) return t('errors.badRequest')
  if (status === 401) return t('errors.unauthorized')
  if (status === 403) return t('errors.forbidden')
  if (status === 404) return t('errors.notFound')
  if (status === 409) return t('errors.conflict')
  if (status === 422) return t('errors.unprocessable')
  if (status >= 500) return t('errors.server')
  return t('errors.unknown')
}

export const apiMessage = normalizeApiError

export function pageContent(payload: any) {
  return Array.isArray(payload) ? payload : (payload?.content || [])
}

export function pageTotal(payload: any) {
  return Array.isArray(payload) ? payload.length : Number(payload?.totalElements || 0)
}
