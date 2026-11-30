import { appLocale } from '../locales'
export function money(value: unknown) {
  return new Intl.NumberFormat(appLocale, { style: 'currency', currency: import.meta.env.VITE_CURRENCY || 'USD' }).format(Number(value || 0))
}
export function pageContent(payload: any) { return Array.isArray(payload) ? payload : payload?.content || [] }
export function pageTotal(payload: any) { return Array.isArray(payload) ? payload.length : Number(payload?.totalElements || 0) }
