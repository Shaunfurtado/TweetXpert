import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import ToolsView from '../views/ToolsView.vue'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import { useAuthStore } from '../stores/auth'

// Navigation guard middleware to check authentication
const requireAuth = async (to, from, next) => {
  const authStore = useAuthStore()

  // If we don't have authentication state yet, check with the server
  if (!authStore.isAuthenticated && !authStore.loading) {
    try {
      await authStore.checkAuth()
    } catch (error) {
      next('/login')
      return
    }
  }

  if (authStore.isAuthenticated) {
    next()
  } else {
    next('/login')
  }
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'root',
      component: HomeView,
      beforeEnter: requireAuth
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView
    },
    {
      path: '/register',
      name: 'register',
      component: RegisterView
    },
    {
      path: '/home',
      name: 'home',
      component: HomeView,
      beforeEnter: requireAuth
    },
    {
      path: '/tools',
      name: 'tools',
      component: ToolsView,
      beforeEnter: requireAuth,
      children: [
        {
          path: '',
          redirect: '/tools/analyze-profile'
        },
        {
          path: 'analyze-profile',
          name: 'analyze-profile',
          component: () => import('../views/AnalyzeUser.vue')
        },
        {
          path: 'extract-followers',
          name: 'extract-followers',
          component: () => import('../views/FollowersView.vue')
        },
        {
          path: 'service-analyze',
          name: 'service-analyze',
          component: () => import('../views/IntegratedWorkflowView.vue')
        }
      ]
    },
    {
      path: '/settings',
      name: 'settings',
      component: () => import('../views/SettingsView.vue'),
      beforeEnter: requireAuth
    },
    {
      path: '/profile',
      name: 'profile',
      component: () => import('../views/ProfileView.vue'),
      beforeEnter: requireAuth
    },
    {
      path: '/history',
      name: 'history',
      component: () => import('../views/HistoryView.vue'),
      beforeEnter: requireAuth
    },
    {
      path: '/analyze-user',
      name: 'analyze-user',
      component: () => import('../views/AnalyzeUser.vue'),
      beforeEnter: requireAuth
    }
  ],
})

export default router
