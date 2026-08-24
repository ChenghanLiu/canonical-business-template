import { enUS } from './en-US'
import { zhCN } from './zh-CN'

export type AppLocale = 'en-US' | 'zh-CN'
type WidenStrings<T> = {
  readonly [K in keyof T]: T[K] extends string ? string : WidenStrings<T[K]>
}
export type LocaleMessages = WidenStrings<typeof enUS>
export type LocalePath = string

const locales: Record<AppLocale, LocaleMessages> = {
  'en-US': enUS,
  'zh-CN': zhCN
}

export const appLocale: AppLocale = normalizeLocale(import.meta.env.VITE_APP_LOCALE)
export const messages = locales[appLocale]

function normalizeLocale(value: unknown): AppLocale {
  return String(value || 'en-US').toLowerCase() === 'zh-cn' ? 'zh-CN' : 'en-US'
}

export function t(path: LocalePath, fallback?: string): string {
  const value = path.split('.').reduce<any>((current, key) => current?.[key], messages)
  return typeof value === 'string' ? value : fallback || path
}

export function localeDate(value: unknown) {
  if (!value) return t('common.notSet')
  const date = new Date(String(value))
  return Number.isNaN(date.getTime()) ? String(value) : date.toLocaleString(appLocale)
}

export function normalizeLabelKey(value: string) {
  return value
    .trim()
    .replace(/([a-z])([A-Z])/g, '$1 $2')
    .replace(/[_-]/g, ' ')
    .replace(/\s+/g, ' ')
    .toLowerCase()
}

const dashboardLabels = Object.fromEntries(
  Object.entries(messages.dashboard)
    .filter((entry): entry is [string, string] => typeof entry[1] === 'string')
    .map(([key, label]) => [normalizeLabelKey(key), label])
)

export function dashboardLabel(value: unknown) {
  const raw = String(value ?? '')
  return dashboardLabels[normalizeLabelKey(raw)] || statusLabel(raw)
}

export function statusLabel(value: unknown) {
  const raw = String(value ?? '')
  const key = raw.toUpperCase()
  return (messages.status as Record<string, string>)[key] || labelize(raw)
}

export function labelize(value: unknown) {
  return String(value ?? '')
    .replace(/([a-z])([A-Z])/g, '$1 $2')
    .replace(/_/g, ' ')
    .replace(/\w\S*/g, (word) => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
}
