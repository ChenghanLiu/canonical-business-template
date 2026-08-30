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

export type GeneratedRoleNavigation = {
  role: string
  runtimeRole: string
  label: string
  path: string
  navId: string
  targetPage: string
  capabilityId: string
}

export const authEntryPolicy: 'PUBLIC_HOME' | 'AUTH_FIRST' = 'PUBLIC_HOME'

export const generatedRoleLandings: GeneratedRoleLanding[] = []

export const generatedDemoAccounts: GeneratedDemoAccount[] = []

export const generatedRoleNavigation: GeneratedRoleNavigation[] = []
