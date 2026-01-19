import { defineStore } from 'pinia'
import { runsApi } from '@/services/runsApi'

export const useRunsStore = defineStore('runs', {
  state: () => ({
    runs: [],
    currentRun: null,
    testCases: [],
    pagination: {
      page: 1,
      perPage: 20,
      total: 0,
    },
    filters: {
      status: null,
      search: '',
    },
    loading: false,
    error: null,
  }),

  getters: {
    totalPages: (state) =>
      Math.ceil(state.pagination.total / state.pagination.perPage),

    filteredTestCases: (state) => {
      let cases = state.testCases
      if (state.filters.status) {
        cases = cases.filter((tc) => tc.status === state.filters.status)
      }
      if (state.filters.search) {
        const search = state.filters.search.toLowerCase()
        cases = cases.filter(
          (tc) =>
            tc.name.toLowerCase().includes(search) ||
            tc.full_name?.toLowerCase().includes(search)
        )
      }
      return cases
    },
  },

  actions: {
    async fetchRuns(projectId, params = {}) {
      this.loading = true
      this.error = null
      try {
        const response = await runsApi.getRuns(projectId, params)
        this.runs = response.data.items || response.data
        if (response.data.total !== undefined) {
          this.pagination.total = response.data.total
        }
      } catch (err) {
        this.error = err.message
        throw err
      } finally {
        this.loading = false
      }
    },

    async fetchRun(projectId, runId) {
      this.loading = true
      this.error = null
      try {
        const response = await runsApi.getRun(projectId, runId)
        this.currentRun = response.data
        this.testCases = response.data.test_cases || []
        return this.currentRun
      } catch (err) {
        this.error = err.message
        throw err
      } finally {
        this.loading = false
      }
    },

    async fetchTestCases(projectId, runId, params = {}) {
      this.loading = true
      this.error = null
      try {
        const response = await runsApi.getTestCases(projectId, runId, params)
        this.testCases = response.data.items || response.data
        if (response.data.total !== undefined) {
          this.pagination.total = response.data.total
        }
      } catch (err) {
        this.error = err.message
        throw err
      } finally {
        this.loading = false
      }
    },

    async deleteRun(projectId, runId) {
      this.loading = true
      this.error = null
      try {
        await runsApi.deleteRun(projectId, runId)
        this.runs = this.runs.filter((r) => r.id !== runId)
        if (this.currentRun?.id === runId) {
          this.currentRun = null
        }
      } catch (err) {
        this.error = err.message
        throw err
      } finally {
        this.loading = false
      }
    },

    setFilters(filters) {
      this.filters = { ...this.filters, ...filters }
    },

    clearFilters() {
      this.filters = { status: null, search: '' }
    },

    setPage(page) {
      this.pagination.page = page
    },
  },
})
