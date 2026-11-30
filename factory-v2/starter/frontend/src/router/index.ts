import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import LoginView from '../views/LoginView.vue'
import AccountView from '../views/AccountView.vue'
import UsersView from '../views/UsersView.vue'
const router = createRouter({ history: createWebHistory(), routes: [
  { path: '/login', component: LoginView },
  { path: '/', component: AccountView, meta: { auth: true } },
  { path: '/users', component: UsersView, meta: { auth: true, permission: 'USER_MANAGE' } }
] })
router.beforeEach(async to => {
  const auth = useAuthStore()
  if (auth.token && !auth.user) await auth.loadMe().catch(() => auth.logout())
  if (to.meta.auth && !auth.isLoggedIn) return '/login'
  if (to.meta.permission && !auth.can(String(to.meta.permission))) return '/'
})
export default router
