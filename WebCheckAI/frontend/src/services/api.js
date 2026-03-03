const API_BASE = '/api'
const POLL_INTERVAL_MS = 10_000  // Poll every 10 seconds

/**
 * Start an AI audit task.
 * Returns immediately with taskId (or instant result for rule failures).
 * @param {object} readingData - The full reading input JSON
 * @returns {Promise<object>} { status: "processing"|"done", taskId?, result? }
 */
export async function startCheckReading(readingData) {
    const res = await fetch(`${API_BASE}/check-reading/start`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(readingData),
    })
    if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }))
        throw new Error(err.detail || `HTTP ${res.status}`)
    }
    return res.json()
}


/**
 * Poll a task's status by ID.
 * @param {string} taskId
 * @returns {Promise<object>} { status: "processing"|"done", result? }
 */
export async function pollTaskStatus(taskId) {
    const res = await fetch(`${API_BASE}/check-reading/status/${taskId}`)
    if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }))
        throw new Error(err.detail || `HTTP ${res.status}`)
    }
    return res.json()
}


/**
 * Full check flow with polling.
 * 1. Starts the task
 * 2. If instant result (rule failure) → returns immediately
 * 3. If processing → polls every 10s until done
 *
 * @param {object} readingData - The reading input JSON
 * @param {function} onProgress - Called with elapsed seconds during polling
 * @returns {Promise<object>} Final { result: {...} }
 */
export async function checkReadingWithPolling(readingData, onProgress) {
    // Step 1: Start the task
    const startResponse = await startCheckReading(readingData)

    // Instant result (rule-based or similarity failure)
    if (startResponse.status === 'done') {
        return startResponse
    }

    // Step 2: Poll for result
    const taskId = startResponse.taskId
    const startTime = Date.now()

    return new Promise((resolve, reject) => {
        const interval = setInterval(async () => {
            try {
                const elapsed = Math.floor((Date.now() - startTime) / 1000)
                if (onProgress) onProgress(elapsed)

                const poll = await pollTaskStatus(taskId)

                if (poll.status === 'done') {
                    clearInterval(interval)
                    resolve(poll)
                }
                // If still "processing", keep polling
            } catch (err) {
                clearInterval(interval)
                reject(err)
            }
        }, POLL_INTERVAL_MS)
    })
}


/**
 * Legacy synchronous check (backward compat — uses the old endpoint).
 */
export async function checkReading(readingData) {
    const res = await fetch(`${API_BASE}/check-reading`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(readingData),
    })
    if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }))
        throw new Error(err.detail || `HTTP ${res.status}`)
    }
    return res.json()
}


/**
 * Call the /api/rewrite-reading endpoint.
 */
export async function rewriteReading(readingData) {
    const res = await fetch(`${API_BASE}/rewrite-reading`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(readingData),
    })
    if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }))
        throw new Error(err.detail || `HTTP ${res.status}`)
    }
    return res.json()
}


/**
 * Download JSON data as a file.
 */
export function downloadJSON(data, filename) {
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
}


/**
 * Save a passed reading to the database.
 */
export async function saveReading(readingData) {
    const res = await fetch(`${API_BASE}/readings`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            id: readingData.id,
            level: readingData.level,
            title: readingData.title || 'Untitled',
            data: readingData,
        }),
    })
    if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }))
        throw new Error(err.detail || `HTTP ${res.status}`)
    }
    return res.json()
}
