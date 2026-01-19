import api from './api'

export const projectsApi = {
  getProjects() {
    return api.get('/projects')
  },

  getProject(id) {
    return api.get(`/projects/${id}`)
  },

  createProject(data) {
    return api.post('/projects', data)
  },

  updateProject(id, data) {
    return api.put(`/projects/${id}`, data)
  },

  deleteProject(id) {
    return api.delete(`/projects/${id}`)
  },

  uploadResults(projectId, file) {
    const formData = new FormData()
    formData.append('file', file)
    return api.post(`/projects/${projectId}/results`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
  },

  getStats(projectId, params = {}) {
    return api.get(`/projects/${projectId}/stats`, { params })
  },

  getTrends(projectId, params = {}) {
    return api.get(`/projects/${projectId}/stats/trends`, { params })
  },
}
