import React, { useEffect, useMemo, useState } from 'react'
import { decideBoost, suggestHashtags, type Platform, validatePost, submitPost, createSchedule, getScheduleStatus, getRecentPosts } from './api'

const appStyles: React.CSSProperties = {
  fontFamily: 'ui-sans-serif, system-ui, Arial, sans-serif',
  maxWidth: 1100,
  margin: '24px auto',
  padding: 16,
}

const tabsStyle: React.CSSProperties = { display:'flex', gap:8, marginBottom:12 }
const tabBtn: React.CSSProperties = { padding:'8px 12px', borderRadius:999, border:'1px solid #d1d5db', background:'#f3f4f6', cursor:'pointer' }
const tabActive: React.CSSProperties = { ...tabBtn, background:'#111827', color:'#fff', borderColor:'#111827' }

const grid: React.CSSProperties = { display:'grid', gridTemplateColumns:'1fr 1fr', gap:16 }
const card: React.CSSProperties = { background:'#fff', border:'1px solid #e5e7eb', borderRadius:12, padding:16, boxShadow:'0 1px 2px rgba(0,0,0,0.05)' }
const label: React.CSSProperties = { fontWeight:600, display:'block', marginBottom:8 }
const input: React.CSSProperties = { width:'100%', padding:'10px 12px', borderRadius:8, border:'1px solid #d1d5db' }
const select: React.CSSProperties = { ...input }
const button: React.CSSProperties = { padding:'10px 14px', borderRadius:8, border:'1px solid #111827', background:'#111827', color:'white', cursor:'pointer' }
const buttonAlt: React.CSSProperties = { ...button, background:'#2563eb', borderColor:'#2563eb' }
const muted: React.CSSProperties = { color:'#6b7280' }
const badge: React.CSSProperties = { padding:'4px 8px', border:'1px solid #d1d5db', borderRadius:999, background:'#f9fafb' }

const platforms: Platform[] = ['X','Instagram','LinkedIn','TikTok','YouTube']

type Issue = { field: string; type: 'error'|'warning'; message: string }

type Tab = 'compose' | 'schedule' | 'history' | 'insights'

export default function App() {
  const [tab, setTab] = useState<Tab>('compose')

  const [text, setText] = useState('Sharing an AI workflow that boosted content productivity by 3x. Watch the short demo and let me know what you think!')
  const [platform, setPlatform] = useState<Platform>('Instagram')
  const [isShortForm, setIsShortForm] = useState(true)
  const [mediaUrl, setMediaUrl] = useState('')
  const [durationSec, setDurationSec] = useState<number | ''>('')
  const [aspectRatio, setAspectRatio] = useState('9:16')
  const [scheduleAt, setScheduleAt] = useState('') // ISO string local

  const [issues, setIssues] = useState<Issue[]>([])

  const [hashtags, setHashtags] = useState<string[]>([])
  const [loadingTags, setLoadingTags] = useState(false)

  const [boost, setBoost] = useState<{recommend: boolean; budget: number; score: number} | null>(null)
  const [loadingBoost, setLoadingBoost] = useState(false)

  const [scheduleId, setScheduleId] = useState<string | null>(null)
  const [scheduleStatus, setScheduleStatus] = useState<string>('')

  const [recent, setRecent] = useState<{ id: string; platform: Platform; createdAt: string; status: string; text: string }[]>([])

  const title = useMemo(() => `AI Content Booster`, [])

  async function onValidate() {
    const res = await validatePost({
      text, platform, isShortForm,
      scheduleTime: scheduleAt || null,
      media: { mediaUrl: mediaUrl || null, durationSec: durationSec === '' ? null : Number(durationSec), aspectRatio }
    })
    setIssues(res.issues)
    return res.valid
  }

  async function onSuggest() {
    setLoadingTags(true)
    setBoost(null)
    try {
      const res = await suggestHashtags({ text, platform, isShortForm })
      setHashtags(res.hashtags)
    } catch (e) { console.error(e); alert('Failed to get hashtags') }
    finally { setLoadingTags(false) }
  }

  async function onDecideBoost() {
    setLoadingBoost(true)
    try {
      const res = await decideBoost({ text, platform, isShortForm })
      setBoost(res)
    } catch (e) { console.error(e); alert('Failed to decide boost') }
    finally { setLoadingBoost(false) }
  }

  async function onSubmit() {
    const valid = await onValidate()
    if (!valid) { alert('Fix validation issues first'); return }
    const resp = await submitPost({
      text, platform, isShortForm,
      scheduleTime: scheduleAt || null,
      media: { mediaUrl: mediaUrl || null, durationSec: durationSec === '' ? null : Number(durationSec), aspectRatio }
    })
    if (resp.queued) {
      // If queued, create an explicit schedule too (UI visibility)
      const sch = await createSchedule({ userId: 'demo', text, platform, isShortForm, mediaUrl: mediaUrl || undefined, runAt: new Date(scheduleAt).toISOString() })
      setScheduleId(sch.scheduleId)
      setScheduleStatus(sch.status)
      setTab('schedule')
    } else {
      alert(`Posted: ${resp.postId}`)
      refreshRecent()
      setTab('history')
    }
  }

  async function refreshRecent() {
    const r = await getRecentPosts(20)
    setRecent(r.posts)
  }

  useEffect(() => { refreshRecent().catch(() => {}) }, [])

  useEffect(() => {
    let t: any
    if (scheduleId) {
      t = setInterval(async () => {
        try {
          const s = await getScheduleStatus(scheduleId!)
          setScheduleStatus(s.status)
          if (s.status === 'posted' || s.status === 'failed') {
            clearInterval(t)
            refreshRecent()
          }
        } catch {}
      }, 3000)
    }
    return () => t && clearInterval(t)
  }, [scheduleId])

  const issueList = issues.length > 0 && (
    <ul style={{marginTop:8}}>
      {issues.map((i, idx) => (
        <li key={idx} style={{color: i.type === 'error' ? '#b91c1c' : '#92400e'}}>
          [{i.type.toUpperCase()}] {i.field}: {i.message}
        </li>
      ))}
    </ul>
  )

  return (
    <div style={appStyles}>
      <h1 style={{fontSize: 24, marginBottom: 8}}>{title}</h1>
      <nav style={tabsStyle}>
        {(['compose','schedule','history','insights'] as Tab[]).map(t => (
          <button key={t} style={tab===t?tabActive:tabBtn} onClick={()=>setTab(t)}>{t[0].toUpperCase()+t.slice(1)}</button>
        ))}
      </nav>

      {tab === 'compose' && (
        <section style={grid}>
          <div style={card}>
            <label style={label}>Content</label>
            <textarea style={{...input, minHeight: 150}} value={text} onChange={e => setText(e.target.value)} />

            <div style={{display:'flex', gap:12, marginTop:12}}>
              <div style={{flex:1}}>
                <label style={label}>Platform</label>
                <select style={select} value={platform} onChange={e => setPlatform(e.target.value as Platform)}>
                  {platforms.map(p => <option key={p} value={p}>{p}</option>)}
                </select>
              </div>
              <div style={{display:'flex', alignItems:'end', gap:8}}>
                <input id="shortform" type="checkbox" checked={isShortForm} onChange={e => setIsShortForm(e.target.checked)} />
                <label htmlFor="shortform">Short-form (Reels/Shorts/TikTok)</label>
              </div>
            </div>

            <div style={{display:'grid', gridTemplateColumns:'1fr 1fr 1fr', gap:12, marginTop:12}}>
              <div>
                <label style={label}>Media URL (optional)</label>
                <input style={input} placeholder="https://..." value={mediaUrl} onChange={e=>setMediaUrl(e.target.value)} />
              </div>
              <div>
                <label style={label}>Duration Sec (optional)</label>
                <input style={input} type="number" min={0} value={durationSec} onChange={e=> setDurationSec(e.target.value === '' ? '' : Number(e.target.value))} />
              </div>
              <div>
                <label style={label}>Aspect Ratio</label>
                <input style={input} value={aspectRatio} onChange={e=>setAspectRatio(e.target.value)} />
              </div>
            </div>

            <div style={{display:'flex', gap: 12, marginTop: 16}}>
              <button style={button} onClick={onSuggest} disabled={loadingTags}>{loadingTags ? 'Generating...' : 'Suggest Hashtags'}</button>
              <button style={buttonAlt} onClick={onDecideBoost} disabled={loadingBoost}>{loadingBoost ? 'Scoring...' : 'Decide Boost'}</button>
              <button style={{...button, background:'#059669', borderColor:'#059669'}} onClick={onSubmit}>Submit</button>
              <button style={{...button, background:'#6b7280', borderColor:'#6b7280'}} onClick={onValidate}>Validate</button>
            </div>

            {issueList}
          </div>

          <div style={card}>
            <h2 style={{fontSize:18, marginBottom:8}}>Suggested Hashtags</h2>
            {hashtags.length === 0 ? (
              <p style={muted}>No suggestions yet. Click "Suggest Hashtags".</p>
            ) : (
              <div style={{display:'flex', gap:8, flexWrap:'wrap'}}>
                {hashtags.map(h => (<span key={h} style={badge}>{h}</span>))}
              </div>
            )}

            <h2 style={{fontSize:18, margin:'16px 0 8px'}}>Boost Recommendation</h2>
            {!boost ? (
              <p style={muted}>Click "Decide Boost" to see a recommendation.</p>
            ) : (
              <div>
                <p><strong>Recommend:</strong> {boost.recommend ? 'Yes' : 'No'}</p>
                <p><strong>Score:</strong> {boost.score}</p>
                <p><strong>Suggested Budget:</strong> ${'{'}boost.budget.toFixed(2){'}'}</p>
              </div>
            )}
          </div>
        </section>
      )}

      {tab === 'schedule' && (
        <section style={card}>
          <h2 style={{fontSize:18, marginBottom:8}}>Create a Schedule</h2>
          <div style={{display:'grid', gridTemplateColumns:'2fr 1fr', gap:12}}>
            <div>
              <label style={label}>Run At (local)</label>
              <input style={input} type="datetime-local" value={scheduleAt} onChange={e=>setScheduleAt(e.target.value)} />
            </div>
            <div style={{display:'flex', alignItems:'end'}}>
              <button style={buttonAlt} onClick={async()=>{
                if (!scheduleAt) { alert('Pick a time'); return }
                const sch = await createSchedule({ userId:'demo', text, platform, isShortForm, mediaUrl: mediaUrl || undefined, runAt: new Date(scheduleAt).toISOString() })
                setScheduleId(sch.scheduleId); setScheduleStatus(sch.status)
              }}>Create</button>
            </div>
          </div>

          {scheduleId && (
            <div style={{marginTop:12}}>
              <p>Schedule ID: <code>{scheduleId}</code></p>
              <p>Status: <strong>{scheduleStatus}</strong></p>
              <button style={button} onClick={async()=>{ const s = await getScheduleStatus(scheduleId); setScheduleStatus(s.status); if (s.status==='posted') refreshRecent(); }}>Refresh Status</button>
            </div>
          )}
        </section>
      )}

      {tab === 'history' && (
        <section style={card}>
          <h2 style={{fontSize:18, marginBottom:8}}>Recent Posts</h2>
          {recent.length === 0 ? (
            <p style={muted}>No posts yet.</p>
          ) : (
            <div style={{display:'grid', gridTemplateColumns:'1fr 1fr', gap:12}}>
              {recent.map(p => (
                <div key={p.id} style={{...card, padding:12}}>
                  <div style={{display:'flex', justifyContent:'space-between'}}>
                    <span style={badge}>{p.platform}</span>
                    <span style={{...badge, background:'#eef2ff'}}>{p.status}</span>
                  </div>
                  <p style={{margin:'8px 0 4px'}}>{p.text}</p>
                  <p style={{...muted, fontSize:12}}>{new Date(p.createdAt).toLocaleString()}</p>
                </div>
              ))}
            </div>
          )}
          <div style={{marginTop:12}}>
            <button style={button} onClick={refreshRecent}>Refresh</button>
          </div>
        </section>
      )}

      {tab === 'insights' && (
        <section style={card}>
          <p style={muted}>Use the app to post a few items; insights aggregate over local history via SQLite.</p>
          <p style={muted}>Use the existing Insights button in the Compose tab to fetch insights from the server.</p>
        </section>
      )}

      <footer style={{textAlign:'center', color:'#9ca3af', marginTop: 24}}>
        Powered by Python + React + optional .NET acceleration. Data persisted locally in data/aicb.sqlite.
      </footer>
    </div>
  )
}
