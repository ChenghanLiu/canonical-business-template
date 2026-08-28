import type { CurrentUser } from '../stores/auth'
import { generatedRoleLandings } from './generatedRolePolicy'

export type SurfaceCapability =
  | 'account.center.view'
  | 'reservation.create.self'
  | 'order.create.self'
  | 'rental.create.self'
  | 'feedback.create.self'
  | 'review.create.self'
  | 'task.execute.assigned'
  | 'operations.workspace.view'
  | 'admin.dashboard.view'
  | 'system.manage'
  | 'notification.read.self'
  | 'forum.post'

export type WorkspaceKind = 'admin' | 'operations' | 'account' | 'worker' | 'home'

export type AuthSurface = {
  user: CurrentUser | null
  can: (permission: string) => boolean | undefined
}

const selfServicePermissions = [
  'BOOKING_CREATE',
  'BOOKING_READ_OWN',
  'ORDER_CREATE',
  'RENTAL_CREATE',
  'WALLET_USE',
  'FEEDBACK_CREATE',
  'REVIEW_CREATE_OWN'
]

const operationsPermissions = [
  'BOOKING_READ_ALL',
  'BOOKING_APPROVE',
  'ORDER_MANAGE',
  'RENTAL_MANAGE',
  'TASK_READ_ALL',
  'TASK_MANAGE',
  'FEEDBACK_MANAGE',
  'REVIEW_MODERATE'
]

const systemPermissions = [
  'USER_MANAGE',
  'RESOURCE_MANAGE',
  'CATEGORY_MANAGE',
  'MEDIA_MANAGE',
  'ANNOUNCEMENT_MANAGE',
  'BANNER_MANAGE'
]

function has(auth: AuthSurface, permission: string) {
  return Boolean(auth.user && auth.can(permission))
}

function hasAny(auth: AuthSurface, permissions: string[]) {
  return permissions.some((permission) => has(auth, permission))
}

export function canSurface(auth: AuthSurface, capability?: SurfaceCapability) {
  if (!capability) return true
  if (!auth.user) return false
  switch (capability) {
    case 'account.center.view':
      return hasAny(auth, selfServicePermissions)
    case 'reservation.create.self':
      return has(auth, 'BOOKING_CREATE')
    case 'order.create.self':
      return has(auth, 'ORDER_CREATE')
    case 'rental.create.self':
      return has(auth, 'RENTAL_CREATE')
    case 'feedback.create.self':
      return has(auth, 'FEEDBACK_CREATE')
    case 'review.create.self':
      return has(auth, 'REVIEW_CREATE_OWN')
    case 'task.execute.assigned':
      return has(auth, 'TASK_READ_ASSIGNED') && (has(auth, 'TASK_START_ASSIGNED') || has(auth, 'TASK_COMPLETE_ASSIGNED'))
    case 'operations.workspace.view':
      return has(auth, 'DASHBOARD_READ') && hasAny(auth, operationsPermissions)
    case 'admin.dashboard.view':
      return has(auth, 'DASHBOARD_READ')
    case 'system.manage':
      return hasAny(auth, systemPermissions)
    case 'notification.read.self':
      return has(auth, 'NOTIFICATION_READ_OWN')
    case 'forum.post':
      return has(auth, 'FORUM_POST')
  }
}

export function workspaceKind(auth: AuthSurface): WorkspaceKind {
  const generated = generatedLandingFor(auth)
  if (generated) return generated.workspace
  if (canSurface(auth, 'admin.dashboard.view') && canSurface(auth, 'system.manage')) return 'admin'
  if (canSurface(auth, 'operations.workspace.view')) return 'operations'
  if (canSurface(auth, 'account.center.view')) return 'account'
  if (canSurface(auth, 'task.execute.assigned')) return 'worker'
  return 'home'
}

export function defaultRouteFor(auth: AuthSurface) {
  const generated = generatedLandingFor(auth)
  if (generated) return generated.route
  switch (workspaceKind(auth)) {
    case 'admin':
    case 'operations':
      return '/admin'
    case 'account':
      return '/account'
    case 'worker':
      return '/tasks'
    default:
      return '/'
  }
}

function generatedLandingFor(auth: AuthSurface) {
  const roles = auth.user?.roles || []
  return generatedRoleLandings.find((landing) => roles.includes(landing.runtimeRole) || roles.includes(landing.role))
}
