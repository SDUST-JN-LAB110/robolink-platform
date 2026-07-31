import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/dashboard' },
    { path: '/login', component: () => import('@/views/LoginView.vue') },
    { path: '/403', component: () => import('@/views/ForbiddenView.vue') },
    {
      path: '/dashboard',
      component: () => import('@/layouts/UserLayout.vue'),
      meta: { requiresAuth: true },
      children: [{ path: '', component: () => import('@/views/user/DashboardView.vue') }],
    },
    {
      path: '/admin',
      component: () => import('@/layouts/AdminLayout.vue'),
      meta: { requiresAuth: true, admin: true },
      children: [
        { path: 'devices', component: () => import('@/views/admin/DeviceManagementView.vue') },
        { path: 'monitor-channels', component: () => import('@/views/admin/MonitorChannelView.vue') },
      ],
    },
  ],
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.token) return '/login'
  if (to.meta.admin && auth.role !== 'ADMIN') return '/403'
  if (to.path === '/login' && auth.token) return auth.role === 'ADMIN' ? '/admin/devices' : '/dashboard'
  return true
})

export default router

