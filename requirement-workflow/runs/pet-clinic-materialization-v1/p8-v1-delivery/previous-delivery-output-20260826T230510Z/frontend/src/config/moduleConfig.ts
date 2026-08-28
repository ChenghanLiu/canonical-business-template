const disabled = new Set(
  String(import.meta.env.VITE_DISABLED_MODULES || '')
    .split(',')
    .map((item) => item.trim().replace(/[-_]/g, '').toLowerCase())
    .filter(Boolean)
)

export function isModuleEnabled(module?: string) {
  if (!module) return true
  return !disabled.has(module.replace(/[-_]/g, '').toLowerCase())
}

export function enabledItems<T extends { module?: string }>(items: T[]) {
  return items.filter((item) => isModuleEnabled(item.module))
}

