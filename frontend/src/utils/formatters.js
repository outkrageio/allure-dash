/**
 * Format a duration in milliseconds to a human-readable string
 */
export function formatDuration(ms) {
  if (ms == null) return '-'
  if (ms < 1000) return `${ms}ms`
  if (ms < 60000) return `${(ms / 1000).toFixed(1)}s`
  if (ms < 3600000) {
    const minutes = Math.floor(ms / 60000)
    const seconds = Math.floor((ms % 60000) / 1000)
    return `${minutes}m ${seconds}s`
  }
  const hours = Math.floor(ms / 3600000)
  const minutes = Math.floor((ms % 3600000) / 60000)
  return `${hours}h ${minutes}m`
}

/**
 * Format a date to a relative time string (e.g., "2 hours ago")
 */
export function formatRelativeTime(date) {
  if (!date) return '-'
  const now = new Date()
  const d = new Date(date)
  const diff = now - d
  const seconds = Math.floor(diff / 1000)
  const minutes = Math.floor(seconds / 60)
  const hours = Math.floor(minutes / 60)
  const days = Math.floor(hours / 24)

  if (seconds < 60) return 'just now'
  if (minutes < 60) return `${minutes}m ago`
  if (hours < 24) return `${hours}h ago`
  if (days < 7) return `${days}d ago`
  return d.toLocaleDateString()
}

/**
 * Format a date to a full date/time string
 */
export function formatDateTime(date) {
  if (!date) return '-'
  return new Date(date).toLocaleString()
}

/**
 * Format a number as a percentage
 */
export function formatPercent(value, decimals = 1) {
  if (value == null) return '-'
  return `${(value * 100).toFixed(decimals)}%`
}

/**
 * Calculate pass rate from counts
 */
export function calculatePassRate(passed, total) {
  if (!total || total === 0) return 0
  return passed / total
}
