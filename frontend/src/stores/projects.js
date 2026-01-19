import { defineStore } from 'pinia'
import { projectsApi } from '@/services/projectsApi'

export const useProjectsStore = defineStore('projects', {
  state: () => ({
    projects: [],
    currentProject: null,
    loading: false,
    error: null,
  }),

  getters: {
    getProjectById: (state) => (id) =>
      state.projects.find((p) => p.id === id),

    projectsSortedByLastRun: (state) =>
      [...state.projects].sort((a, b) => {
        const aDate = a.last_run?.created_at || '1970-01-01'
        const bDate = b.last_run?.created_at || '1970-01-01'
        return new Date(bDate) - new Date(aDate)
      }),
  },

  actions: {
    async fetchProjects() {
      this.loading = true
      this.error = null
      try {
        const response = await projectsApi.getProjects()
        this.projects = response.data
      } catch (err) {
        this.error = err.message
        throw err
      } finally {
        this.loading = false
      }
    },

    async fetchProject(id) {
      this.loading = true
      this.error = null
      try {
        const response = await projectsApi.getProject(id)
        this.currentProject = response.data
        return this.currentProject
      } catch (err) {
        this.error = err.message
        throw err
      } finally {
        this.loading = false
      }
    },

    async createProject(data) {
      this.loading = true
      this.error = null
      try {
        const response = await projectsApi.createProject(data)
        this.projects.push(response.data)
        return response.data
      } catch (err) {
        this.error = err.message
        throw err
      } finally {
        this.loading = false
      }
    },

    async updateProject(id, data) {
      this.loading = true
      this.error = null
      try {
        const response = await projectsApi.updateProject(id, data)
        const index = this.projects.findIndex((p) => p.id === id)
        if (index !== -1) {
          this.projects[index] = response.data
        }
        if (this.currentProject?.id === id) {
          this.currentProject = response.data
        }
        return response.data
      } catch (err) {
        this.error = err.message
        throw err
      } finally {
        this.loading = false
      }
    },

    async deleteProject(id) {
      this.loading = true
      this.error = null
      try {
        await projectsApi.deleteProject(id)
        this.projects = this.projects.filter((p) => p.id !== id)
        if (this.currentProject?.id === id) {
          this.currentProject = null
        }
      } catch (err) {
        this.error = err.message
        throw err
      } finally {
        this.loading = false
      }
    },
  },
})
