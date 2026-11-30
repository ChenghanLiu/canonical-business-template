const en: Record<string, string> = {
  'actions.cancel': 'Cancel', 'actions.save': 'Save', 'actions.confirm': 'Confirm', 'actions.close': 'Close', 'actions.search': 'Search',
  'navigation.menu': 'Menu', 'navigation.openMenu': 'Open menu', 'navigation.navigation': 'Navigation', 'navigation.primaryNavigation': 'Main navigation',
  'states.emptyTitle': 'No records', 'states.emptyDescription': 'Nothing to display yet.',
  'states.failedTitle': 'Unable to load', 'states.failedDescription': 'Please try again.',
  'media.mediaSlot': 'Image', 'dashboard.analytics.empty': 'No data', 'dashboard.analytics.emptyDescription': 'No data available.',
  'dashboard.analytics.genericCategory': 'Category', 'account.title': 'Account', 'auth.login': 'Sign in',
  'auth.username': 'Username', 'auth.password': 'Password'
}
const zh: Record<string, string> = {
  ...en, 'actions.cancel': '取消', 'actions.save': '保存', 'actions.confirm': '确认', 'actions.close': '关闭', 'actions.search': '搜索',
  'navigation.menu': '菜单', 'navigation.openMenu': '打开菜单', 'navigation.navigation': '导航', 'navigation.primaryNavigation': '主导航',
  'states.emptyTitle': '暂无记录', 'states.emptyDescription': '暂无可显示的内容。', 'states.failedTitle': '加载失败', 'states.failedDescription': '请重试。',
  'media.mediaSlot': '图片', 'dashboard.analytics.empty': '暂无数据', 'dashboard.analytics.emptyDescription': '暂无可显示的数据。',
  'account.title': '账户', 'auth.login': '登录', 'auth.username': '用户名', 'auth.password': '密码'
}
export const appLocale = import.meta.env.VITE_APP_LOCALE === 'zh-CN' ? 'zh-CN' : 'en-US'
export function t(key: string, fallback?: string) { return (appLocale === 'zh-CN' ? zh : en)[key] || fallback || key }
