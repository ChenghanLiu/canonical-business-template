export type GeneratedDemoAccount = {
  role: string
  username: string
  password: string
  displayName: string
  enabled: boolean
  landing: string
  route: string
}

export type GeneratedRoleLanding = {
  role: string
  runtimeRole: string
  landing: string
  route: string
  workspace: 'admin' | 'operations' | 'account' | 'worker' | 'home'
}

export const authEntryPolicy: 'PUBLIC_HOME' | 'AUTH_FIRST' = 'AUTH_FIRST'

export const generatedRoleLandings: GeneratedRoleLanding[] = [
  { role: 'OWNER', runtimeRole: 'OWNER', landing: 'ACCOUNT_CENTER', route: '/account', workspace: 'account' },
  { role: 'VET', runtimeRole: 'VET', landing: 'PERSONAL_WORKSPACE', route: '/tasks', workspace: 'worker' },
  { role: 'RECEPTION', runtimeRole: 'RECEPTION', landing: 'OPERATIONAL', route: '/admin', workspace: 'operations' },
  { role: 'ADMIN', runtimeRole: 'ADMIN', landing: 'EXECUTIVE', route: '/admin', workspace: 'admin' },
]

export const generatedDemoAccounts: GeneratedDemoAccount[] = [
  { role: 'OWNER', username: 'owner1', password: 'user123', displayName: '宠物主人', enabled: true, landing: 'ACCOUNT_CENTER', route: '/account' },
  { role: 'VET', username: 'vet1', password: 'user123', displayName: '兽医', enabled: true, landing: 'PERSONAL_WORKSPACE', route: '/tasks' },
  { role: 'RECEPTION', username: 'reception1', password: 'user123', displayName: '前台', enabled: true, landing: 'OPERATIONAL', route: '/admin' },
  { role: 'ADMIN', username: 'admin1', password: 'user123', displayName: '系统管理员', enabled: true, landing: 'EXECUTIVE', route: '/admin' },
]
