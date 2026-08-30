import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import PublicLayout from '../layouts/PublicLayout.vue'
import AdminLayout from '../layouts/AdminLayout.vue'
import LoginView from '../views/LoginView.vue'
import AccessDeniedView from '../views/AccessDeniedView.vue'
import HomeView from '../views/HomeView.vue'
import BlueprintPageView from '../views/BlueprintPageView.vue'
import ResourcesView from '../views/user/ResourcesView.vue'
import AccountCenterView from '../views/user/AccountCenterView.vue'
import ResourceDetailView from '../views/user/ResourceDetailView.vue'
import ForumView from '../views/user/ForumView.vue'
import FeedbackView from '../views/user/FeedbackView.vue'
import TaskWorkspaceView from '../views/user/TaskWorkspaceView.vue'
import ReviewsView from '../views/user/ReviewsView.vue'
import NotificationsView from '../views/user/NotificationsView.vue'
import DashboardView from '../views/admin/DashboardView.vue'
import AdminTableView from '../views/admin/AdminTableView.vue'
import ReviewAdminView from '../views/admin/ReviewAdminView.vue'
import RoleMatrixView from '../views/admin/RoleMatrixView.vue'
import MediaAdminView from '../views/admin/MediaAdminView.vue'
import UIShowcaseView from '../views/dev/UIShowcaseView.vue'
import { isModuleEnabled } from '../config/moduleConfig'
import { canSurface, defaultRouteFor, type SurfaceCapability } from '../config/surfacePolicy'
import { authEntryPolicy } from '../config/generatedRolePolicy'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', component: LoginView },
    { path: '/access-denied', component: AccessDeniedView },
    { path: '/ui-showcase', component: UIShowcaseView },
    { path: '/ui-dna-showcase', component: UIShowcaseView },
    {
      path: '/',
      component: PublicLayout,
      children: [
        { path: '', component: HomeView },
        { path: 'page-:pageId', component: BlueprintPageView, meta: { auth: true } },
        { path: 'resources', component: ResourcesView, meta: { module: 'catalog' } },
        { path: 'resources/:id', component: ResourceDetailView, meta: { module: 'catalog' } },
        { path: 'account', component: AccountCenterView, meta: { auth: true, capability: 'account.center.view' } },
        { path: 'operations', redirect: () => defaultRouteFor(useAuthStore()) },
        { path: 'forum', component: ForumView, meta: { module: 'forum' } },
        { path: 'feedback', component: FeedbackView, meta: { auth: true, permission: 'FEEDBACK_CREATE', capability: 'feedback.create.self', module: 'feedback' } },
        { path: 'tasks', component: TaskWorkspaceView, meta: { auth: true, permission: 'TASK_READ_ASSIGNED', capability: 'task.execute.assigned', module: 'task' } },
        { path: 'reviews', component: ReviewsView, meta: { auth: true, permission: 'REVIEW_CREATE_OWN', capability: 'review.create.self', module: 'review' } },
        { path: 'notifications', component: NotificationsView, meta: { auth: true, permission: 'NOTIFICATION_READ_OWN', capability: 'notification.read.self', module: 'notificationInApp' } }
      ]
    },
    {
      path: '/admin',
      component: AdminLayout,
      meta: { auth: true, permission: 'DASHBOARD_READ', capability: 'admin.dashboard.view' },
      children: [
        { path: '', component: DashboardView },
        { path: 'users', component: AdminTableView, props: { module: 'users' }, meta: { permission: 'USER_MANAGE' } },
        { path: 'resources', component: AdminTableView, props: { module: 'resources' }, meta: { permission: 'RESOURCE_MANAGE', module: 'catalog' } },
        { path: 'categories', component: AdminTableView, props: { module: 'categories' }, meta: { permission: 'CATEGORY_MANAGE', module: 'category' } },
        { path: 'bookings', component: AdminTableView, props: { module: 'bookings' }, meta: { permission: 'BOOKING_READ_ALL', module: 'reservation' } },
        { path: 'tasks', component: AdminTableView, props: { module: 'tasks' }, meta: { permission: 'TASK_READ_ALL', module: 'task' } },
        { path: 'orders', component: AdminTableView, props: { module: 'orders' }, meta: { permission: 'ORDER_MANAGE', module: 'order' } },
        { path: 'reviews', component: ReviewAdminView, meta: { permission: 'REVIEW_MODERATE', module: 'review' } },
        { path: 'feedback', component: AdminTableView, props: { module: 'feedback' }, meta: { permission: 'FEEDBACK_MANAGE', module: 'feedback' } },
        { path: 'content', component: AdminTableView, props: { module: 'content' }, meta: { permission: 'ANNOUNCEMENT_MANAGE', module: 'content' } },
        { path: 'banners', component: AdminTableView, props: { module: 'banners' }, meta: { permission: 'BANNER_MANAGE', module: 'content' } },
        { path: 'notifications', component: AdminTableView, props: { module: 'notifications' }, meta: { permission: 'USER_MANAGE', module: 'notificationInApp' } },
        { path: 'roles', component: RoleMatrixView, meta: { permission: 'USER_MANAGE' } },
        { path: 'media', component: MediaAdminView, meta: { permission: 'MEDIA_MANAGE' } }
      ]
    }
  ]
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (auth.token && !auth.user) await auth.loadMe().catch(() => auth.logout())
  if (to.path === '/' && authEntryPolicy === 'AUTH_FIRST') return auth.isLoggedIn ? defaultRouteFor(auth) : '/login'
  if (to.meta.auth && !auth.isLoggedIn) return '/login'
  const module = to.meta.module as string | undefined
  if (module && !isModuleEnabled(module)) return '/'
  const permission = to.meta.permission as string | undefined
  if (permission && !auth.can(permission)) return '/access-denied'
  const capability = to.meta.capability as SurfaceCapability | undefined
  if (capability && !canSurface(auth, capability)) return '/access-denied'
})

export default router
