import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: () => import('@/views/DashboardView.vue'),
  },
  {
    path: '/projects/:projectId',
    name: 'Project',
    component: () => import('@/views/ProjectView.vue'),
    props: true,
  },
  {
    path: '/projects/:projectId/runs/:runId',
    name: 'RunDetail',
    component: () => import('@/views/RunDetailView.vue'),
    props: true,
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFoundView.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
