import { t } from '../locales'
import { term } from './terminology'
import type { SurfaceCapability } from './surfacePolicy'

export const demoEntities = [
  { id: 1, name: 'Catalog Item A', category: 'Equipment', status: 'ACTIVE', rate: '$24 / hour', availability: '8 of 10 available', imageKind: 'entity', meta: ['Reservation enabled', 'Wallet optional'] },
  { id: 2, name: 'Service Room', category: 'Facility', status: 'ACTIVE', rate: '$80 / session', availability: '3 slots today', imageKind: 'venue', meta: ['Approval required', 'Staff assisted'] },
  { id: 3, name: 'Guided Session', category: 'Service', status: 'MAINTENANCE', rate: '$45 / visit', availability: 'Paused', imageKind: 'profile', meta: ['Provider assigned', 'Waitlist open'] }
]

export const demoNotices = [
  { title: t('status.MAINTENANCE'), body: t('dashboard.queueEmptyDescription'), tone: 'warning' },
  { title: t('dashboard.review'), body: t('dashboard.description'), tone: 'info' },
  { title: term('feedback'), body: t('notification.description'), tone: 'success' }
]

export const demoWorkflow = [
  { label: t('status.CREATED'), time: '09:12', detail: t('dashboard.myReservations'), state: 'done' },
  { label: t('dashboard.review'), time: '09:18', detail: t('dashboard.queueEmptyDescription'), state: 'done' },
  { label: t('admin.paymentStatus'), time: '09:24', detail: t('dashboard.walletLedger'), state: 'done' },
  { label: t('status.FULFILLED'), time: t('actions.next'), detail: t('dashboard.nothingAssignedDescription'), state: 'current' }
]

type DemoNavItem = { label: string; path: string; description: string; permission?: string; capability?: SurfaceCapability; module?: string }
type DemoNavGroup = { title: string; items: DemoNavItem[] }

export const demoNavGroups: DemoNavGroup[] = [
  {
    title: t('dashboard.overview'),
    items: [
      { label: t('navigation.home'), path: '/', description: t('home.featuredCatalogDescription') },
      { label: term('dashboard'), path: '/admin', description: t('dashboard.description'), permission: 'DASHBOARD_READ', capability: 'admin.dashboard.view', module: 'dashboard' },
      { label: term('catalog', 'plural'), path: '/resources', description: t('home.exploreCatalogDescription'), module: 'catalog' }
    ]
  },
  {
    title: t('account.activity'),
    items: [
      { label: term('reservation', 'plural'), path: '/account', description: t('account.description'), permission: 'BOOKING_CREATE', capability: 'reservation.create.self', module: 'reservation' },
      { label: term('task', 'plural'), path: '/tasks', description: t('dashboard.nothingAssignedDescription'), permission: 'TASK_READ_ASSIGNED', capability: 'task.execute.assigned', module: 'task' },
      { label: term('review', 'plural'), path: '/reviews', description: t('reviews.description'), permission: 'REVIEW_CREATE_OWN', capability: 'review.create.self', module: 'review' },
      { label: term('notification', 'plural'), path: '/notifications', description: t('notification.description'), permission: 'NOTIFICATION_READ_OWN', capability: 'notification.read.self', module: 'notificationInApp' },
      { label: t('admin.wallet'), path: '/account', description: t('dashboard.noLedgerActivityDescription'), permission: 'WALLET_USE', capability: 'account.center.view', module: 'walletDemo' },
      { label: term('feedback'), path: '/feedback', description: t('home.accountDescription'), permission: 'FEEDBACK_CREATE', capability: 'feedback.create.self', module: 'feedback' }
    ]
  },
  {
    title: t('navigation.operations'),
    items: [
      { label: term('catalog', 'plural'), path: '/admin/resources', description: t('admin.crudDescription'), permission: 'RESOURCE_MANAGE', capability: 'operations.workspace.view', module: 'catalog' },
      { label: term('category', 'plural'), path: '/admin/categories', description: t('admin.crudDescription'), permission: 'CATEGORY_MANAGE', capability: 'system.manage', module: 'category' },
      { label: term('reservation', 'plural'), path: '/admin/bookings', description: t('dashboard.review'), permission: 'BOOKING_READ_ALL', capability: 'operations.workspace.view', module: 'reservation' },
      { label: term('task', 'plural'), path: '/admin/tasks', description: t('dashboard.operational'), permission: 'TASK_READ_ALL', capability: 'operations.workspace.view', module: 'task' },
      { label: term('order', 'plural'), path: '/admin/orders', description: t('admin.crudDescription'), permission: 'ORDER_MANAGE', capability: 'operations.workspace.view', module: 'order' },
      { label: term('review', 'plural'), path: '/admin/reviews', description: t('reviews.moderationDescription'), permission: 'REVIEW_MODERATE', capability: 'operations.workspace.view', module: 'review' }
    ]
  },
  {
    title: t('admin.peopleAccess'),
    items: [
      { label: t('admin.users'), path: '/admin/users', description: t('admin.peopleAccess'), permission: 'USER_MANAGE', capability: 'system.manage', module: 'identity' },
      { label: t('admin.roles'), path: '/admin/roles', description: t('admin.roleMatrixDescription'), permission: 'USER_MANAGE', capability: 'system.manage', module: 'identity' },
      { label: term('notification', 'plural'), path: '/admin/notifications', description: t('notification.description'), permission: 'USER_MANAGE', capability: 'system.manage', module: 'notificationInApp' }
    ]
  },
  {
    title: t('admin.contentMedia'),
    items: [
      { label: t('admin.content'), path: '/admin/content', description: t('home.announcementsDescription'), permission: 'ANNOUNCEMENT_MANAGE', capability: 'system.manage', module: 'content' },
      { label: t('admin.banners'), path: '/admin/banners', description: t('home.heroMedia'), permission: 'BANNER_MANAGE', capability: 'system.manage', module: 'content' },
      { label: t('media.library'), path: '/admin/media', description: t('admin.mediaDescription'), permission: 'MEDIA_MANAGE', capability: 'system.manage', module: 'media' }
    ]
  },
  {
    title: term('forum', 'plural'),
    items: [
      { label: term('forum', 'plural'), path: '/forum', description: t('forum.description'), module: 'forum' },
      { label: t('admin.forumModeration'), path: '/forum', description: t('forum.moderate'), permission: 'FORUM_MODERATE', capability: 'operations.workspace.view', module: 'forum' }
    ]
  },
  {
    title: t('admin.support'),
    items: [
      { label: term('feedback'), path: '/admin/feedback', description: t('home.accountDescription'), permission: 'FEEDBACK_MANAGE', capability: 'operations.workspace.view', module: 'feedback' }
    ]
  }
]
