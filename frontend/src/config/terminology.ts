import { appLocale, type AppLocale } from '../locales'

export type TermKey =
  | 'catalog'
  | 'category'
  | 'reservation'
  | 'order'
  | 'task'
  | 'review'
  | 'feedback'
  | 'forum'
  | 'notification'
  | 'dashboard'

type Term = { singular: string; plural: string }

const defaults: Record<AppLocale, Record<TermKey, Term>> = {
  'en-US': {
    catalog: { singular: 'Catalog Item', plural: 'Catalog' },
    category: { singular: 'Category', plural: 'Categories' },
    reservation: { singular: 'Reservation', plural: 'Reservations' },
    order: { singular: 'Order', plural: 'Orders' },
    task: { singular: 'Task', plural: 'Tasks' },
    review: { singular: 'Review', plural: 'Reviews' },
    feedback: { singular: 'Feedback', plural: 'Feedback' },
    forum: { singular: 'Forum Post', plural: 'Forum' },
    notification: { singular: 'Notification', plural: 'Notifications' },
    dashboard: { singular: 'Dashboard', plural: 'Dashboard' }
  },
  'zh-CN': {
    catalog: { singular: '目录项', plural: '目录' },
    category: { singular: '分类', plural: '分类' },
    reservation: { singular: '预约', plural: '预约' },
    order: { singular: '订单', plural: '订单' },
    task: { singular: '任务', plural: '任务' },
    review: { singular: '评价', plural: '评价' },
    feedback: { singular: '反馈', plural: '反馈' },
    forum: { singular: '帖子', plural: '社区' },
    notification: { singular: '通知', plural: '通知' },
    dashboard: { singular: '仪表盘', plural: '仪表盘' }
  }
}

const envOverrides = parseOverrides(import.meta.env.VITE_TERMINOLOGY_OVERRIDES)

function parseOverrides(raw: unknown): Partial<Record<TermKey, Partial<Term>>> {
  if (!raw) return {}
  try {
    return JSON.parse(String(raw))
  } catch {
    return {}
  }
}

export function term(key: TermKey, form: keyof Term = 'singular') {
  return envOverrides[key]?.[form] || defaults[appLocale][key][form]
}
