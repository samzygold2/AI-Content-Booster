export type Platform = 'X' | 'Instagram' | 'LinkedIn' | 'TikTok' | 'YouTube'

export async function suggestHashtags(params: { text: string; platform: Platform; isShortForm: boolean }) {
  const res = await fetch('/api/hashtags/suggest', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params),
  })
  if (!res.ok) throw new Error('Failed to suggest hashtags')
  return (await res.json()) as { hashtags: string[] }
}

export async function decideBoost(params: {
  text: string
  platform: Platform
  isShortForm: boolean
  views?: number
  likes?: number
  comments?: number
  avgWatchSec?: number
}) {
  const res = await fetch('/api/boost/decide', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params),
  })
  if (!res.ok) throw new Error('Failed to decide boost')
  return (await res.json()) as { recommend: boolean; budget: number; score: number }
}

export async function validatePost(params: {
  text: string
  platform: Platform
  isShortForm: boolean
  scheduleTime?: string | null
  media?: { mediaUrl?: string | null; durationSec?: number | null; aspectRatio?: string | null }
}) {
  const res = await fetch('/api/posting/validate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params),
  })
  if (!res.ok) throw new Error('Failed to validate post')
  return (await res.json()) as { valid: boolean; issues: { field: string; type: 'error'|'warning'; message: string }[] }
}

export async function submitPost(params: {
  text: string
  platform: Platform
  isShortForm: boolean
  scheduleTime?: string | null
  media?: { mediaUrl?: string | null; durationSec?: number | null; aspectRatio?: string | null }
}) {
  const res = await fetch('/api/posting/submit', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params),
  })
  if (!res.ok) throw new Error('Failed to submit post')
  return (await res.json()) as { queued: boolean; postId?: string; validation: { valid: boolean; issues: any[] } }
}

export async function createSchedule(params: {
  userId: string
  text: string
  platform: Platform
  isShortForm: boolean
  mediaUrl?: string
  runAt: string
}) {
  const res = await fetch('/api/schedule/create', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params),
  })
  if (!res.ok) throw new Error('Failed to create schedule')
  return (await res.json()) as { scheduleId: string; status: string }
}

export async function getScheduleStatus(scheduleId: string) {
  const res = await fetch(`/api/schedule/${scheduleId}/status`)
  if (!res.ok) throw new Error('Failed to get schedule status')
  return (await res.json()) as { scheduleId: string; status: string }
}

export async function getRecentPosts(limit = 20) {
  const res = await fetch(`/api/posts/recent?limit=${encodeURIComponent(limit)}`)
  if (!res.ok) throw new Error('Failed to get recent posts')
  return (await res.json()) as { posts: { id: string; platform: Platform; createdAt: string; status: string; text: string }[] }
}
