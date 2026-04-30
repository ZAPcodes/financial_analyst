const BASE = '/api'

export async function uploadDocument(file: File) {
  const form = new FormData()
  form.append('file', file)
  const res = await fetch(`${BASE}/upload`, { method: 'POST', body: form })
  if (!res.ok) throw new Error(await res.text())
  return res.json()
}

export async function analyzeDocument(sessionId: string) {
  // The pipeline takes ~80s due to rate limiting.
  // We'll poll the backend until it's done or errors out.
  const timeout = 300_000 // 5 min
  const start = Date.now()
  
  while (Date.now() - start < timeout) {
    const res = await fetch(`${BASE}/analyze/${sessionId}`, { method: 'POST' })
    if (!res.ok) throw new Error(await res.text())
    
    const data = await res.json()
    if (data.status === 'complete') {
      return data
    } else if (data.status === 'error') {
      throw new Error(data.error || 'Analysis failed')
    }
    
    // If status is 'analyzing', wait 5 seconds and poll again
    await new Promise(r => setTimeout(r, 5000))
  }
  
  throw new Error('Analysis timed out after 5 minutes')
}

export async function getSessionStatus(sessionId: string) {
  const res = await fetch(`${BASE}/sessions/${sessionId}`)
  if (!res.ok) throw new Error(await res.text())
  return res.json()
}

export async function analyzeBalanceSheet(sessionId: string) {
  const controller = new AbortController()
  const timeout = setTimeout(() => controller.abort(), 120_000) // 2 min

  try {
    const res = await fetch(`${BASE}/balance-sheet/${sessionId}`, {
      method: 'POST',
      signal: controller.signal,
    })
    if (!res.ok) throw new Error(await res.text())
    return res.json()
  } finally {
    clearTimeout(timeout)
  }
}

export async function chatWithDocument(sessionId: string, query: string) {
  const controller = new AbortController()
  const timeout = setTimeout(() => controller.abort(), 60_000) // 1 min

  try {
    const res = await fetch(`${BASE}/chat/${sessionId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query }),
      signal: controller.signal,
    })
    if (!res.ok) throw new Error(await res.text())
    return res.json()
  } finally {
    clearTimeout(timeout)
  }
}
