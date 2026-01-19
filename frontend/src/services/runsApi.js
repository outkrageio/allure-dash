import api from './api'

export const runsApi = {
  getRuns(projectId, params = {}) {
    return api.get(`/projects/${projectId}/runs`, { params })
  },

  getRun(projectId, runId) {
    return api.get(`/projects/${projectId}/runs/${runId}`)
  },

  getTestCases(projectId, runId, params = {}) {
    return api.get(`/projects/${projectId}/runs/${runId}/cases`, { params })
  },

  getTestCase(projectId, runId, caseId) {
    return api.get(`/projects/${projectId}/runs/${runId}/cases/${caseId}`)
  },

  deleteRun(projectId, runId) {
    return api.delete(`/projects/${projectId}/runs/${runId}`)
  },
}
