import { useState, useEffect, useCallback } from 'react'
import { downloadJSON } from '../services/api.js'

const HSK_LEVELS = [1, 2, 3, 4, 5]
const LEVEL_COLORS = {
    1: 'from-emerald-500 to-emerald-600',
    2: 'from-sky-500 to-sky-600',
    3: 'from-violet-500 to-violet-600',
    4: 'from-amber-500 to-amber-600',
    5: 'from-rose-500 to-rose-600',
}

export default function Dashboard() {
    const [activeLevel, setActiveLevel] = useState(1)
    const [readings, setReadings] = useState([])
    const [stats, setStats] = useState({})
    const [isLoading, setIsLoading] = useState(true)

    const fetchData = useCallback(async () => {
        setIsLoading(true)
        try {
            const [readingsRes, statsRes] = await Promise.all([
                fetch(`/api/readings?level=${activeLevel}`).then(r => r.json()),
                fetch('/api/readings/stats').then(r => r.json()),
            ])
            setReadings(readingsRes.readings || [])
            setStats(statsRes.stats || {})
        } catch (err) {
            console.error('Failed to fetch readings:', err)
        } finally {
            setIsLoading(false)
        }
    }, [activeLevel])

    useEffect(() => { fetchData() }, [fetchData])

    const unusedReadings = readings.filter(r => r.status === 'unused')
    const usedReadings = readings.filter(r => r.status === 'used')

    const handleDownload = async (reading) => {
        downloadJSON(reading.data, `${reading.id}.json`)
        // Update status to "used"
        try {
            await fetch(`/api/readings/${reading.id}/status`, {
                method: 'PATCH',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ status: 'used' }),
            })
            fetchData()
        } catch (err) {
            console.error('Failed to update status:', err)
        }
    }

    const handleRedownload = (reading) => {
        downloadJSON(reading.data, `${reading.id}.json`)
    }

    const handleDelete = async (reading) => {
        if (!confirm(`Delete "${reading.title}"?`)) return
        try {
            await fetch(`/api/readings/${reading.id}`, { method: 'DELETE' })
            fetchData()
        } catch (err) {
            console.error('Failed to delete:', err)
        }
    }

    return (
        <div className="max-w-6xl mx-auto px-6 py-8">
            {/* Page Header */}
            <div className="mb-8">
                <h2 className="text-2xl font-bold text-text-primary mb-1">Dashboard</h2>
                <p className="text-sm text-text-muted">Manage your checked reading passages by HSK level.</p>
            </div>

            {/* HSK Level Tabs */}
            <div className="flex gap-2 mb-8">
                {HSK_LEVELS.map(level => {
                    const levelStats = stats[level] || { total: 0, unused: 0, used: 0 }
                    const isActive = activeLevel === level
                    return (
                        <button
                            key={level}
                            onClick={() => setActiveLevel(level)}
                            className={`relative flex-1 py-3 px-4 rounded-xl text-sm font-bold transition-all duration-300 cursor-pointer ${isActive
                                    ? `bg-gradient-to-r ${LEVEL_COLORS[level]} text-white shadow-lg scale-[1.02]`
                                    : 'bg-surface-light border border-border text-text-secondary hover:text-text-primary hover:border-primary/30'
                                }`}
                        >
                            <span className="block">HSK {level}</span>
                            <span className={`block text-[10px] mt-0.5 font-medium ${isActive ? 'text-white/80' : 'text-text-muted'}`}>
                                {levelStats.total} files
                            </span>
                            {levelStats.unused > 0 && (
                                <span className="absolute -top-1.5 -right-1.5 w-5 h-5 bg-accent-orange text-white text-[10px] font-bold rounded-full flex items-center justify-center shadow-md">
                                    {levelStats.unused}
                                </span>
                            )}
                        </button>
                    )
                })}
            </div>

            {/* Loading */}
            {isLoading && (
                <div className="flex items-center justify-center py-20">
                    <div className="spinner" />
                    <span className="text-text-muted ml-3 text-sm">Loading...</span>
                </div>
            )}

            {!isLoading && (
                <div className="space-y-8 animate-fade-in">
                    {/* Unused Readings */}
                    <ReadingSection
                        title="Bài đọc chưa sử dụng"
                        subtitle="Readings that passed AI check but haven't been downloaded"
                        icon="unused"
                        readings={unusedReadings}
                        actions={(reading) => (
                            <button
                                onClick={() => handleDownload(reading)}
                                className="flex items-center gap-1.5 px-3 py-1.5 bg-accent-green/10 text-accent-green text-xs font-semibold rounded-lg hover:bg-accent-green/20 transition-colors cursor-pointer"
                            >
                                <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                                    <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 0 0 5.25 21h13.5A2.25 2.25 0 0 0 21 18.75V16.5M16.5 12 12 16.5m0 0L7.5 12m4.5 4.5V3" />
                                </svg>
                                Download
                            </button>
                        )}
                    />

                    {/* Used Readings */}
                    <ReadingSection
                        title="Bài đọc đã sử dụng"
                        subtitle="Readings that have been downloaded"
                        icon="used"
                        readings={usedReadings}
                        actions={(reading) => (
                            <div className="flex gap-2">
                                <button
                                    onClick={() => handleRedownload(reading)}
                                    className="flex items-center gap-1.5 px-3 py-1.5 bg-accent-blue/10 text-accent-blue text-xs font-semibold rounded-lg hover:bg-accent-blue/20 transition-colors cursor-pointer"
                                >
                                    <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                                        <path strokeLinecap="round" strokeLinejoin="round" d="M16.023 9.348h4.992v-.001M2.985 19.644v-4.992m0 0h4.992m-4.993 0 3.181 3.183a8.25 8.25 0 0 0 13.803-3.7M4.031 9.865a8.25 8.25 0 0 1 13.803-3.7l3.181 3.182" />
                                    </svg>
                                    Re-download
                                </button>
                                <button
                                    onClick={() => handleDelete(reading)}
                                    className="flex items-center gap-1.5 px-3 py-1.5 bg-accent-red/10 text-accent-red text-xs font-semibold rounded-lg hover:bg-accent-red/20 transition-colors cursor-pointer"
                                >
                                    <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                                        <path strokeLinecap="round" strokeLinejoin="round" d="m14.74 9-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 0 1-2.244 2.077H8.084a2.25 2.25 0 0 1-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 0 0-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 0 1 3.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 0 0-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 0 0-7.5 0" />
                                    </svg>
                                    Delete
                                </button>
                            </div>
                        )}
                    />
                </div>
            )}
        </div>
    )
}

function ReadingSection({ title, subtitle, icon, readings, actions }) {
    const isEmpty = readings.length === 0

    return (
        <div className="bg-surface-light border border-border rounded-2xl overflow-hidden">
            {/* Section Header */}
            <div className="px-6 py-4 border-b border-border flex items-center justify-between">
                <div className="flex items-center gap-3">
                    <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${icon === 'unused' ? 'bg-accent-orange/10' : 'bg-accent-blue/10'
                        }`}>
                        {icon === 'unused' ? (
                            <svg className="w-4 h-4 text-accent-orange" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                                <path strokeLinecap="round" strokeLinejoin="round" d="M12 6v6h4.5m4.5 0a9 9 0 1 1-18 0 9 9 0 0 1 18 0Z" />
                            </svg>
                        ) : (
                            <svg className="w-4 h-4 text-accent-blue" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                                <path strokeLinecap="round" strokeLinejoin="round" d="m4.5 12.75 6 6 9-13.5" />
                            </svg>
                        )}
                    </div>
                    <div>
                        <h3 className="text-sm font-bold text-text-primary">{title}</h3>
                        <p className="text-[11px] text-text-muted">{subtitle}</p>
                    </div>
                </div>
                <span className={`text-xs font-bold px-2.5 py-1 rounded-full ${icon === 'unused'
                        ? 'bg-accent-orange/10 text-accent-orange'
                        : 'bg-accent-blue/10 text-accent-blue'
                    }`}>
                    {readings.length}
                </span>
            </div>

            {/* Table */}
            {isEmpty ? (
                <div className="px-6 py-10 text-center">
                    <p className="text-sm text-text-muted">No readings in this category</p>
                </div>
            ) : (
                <div className="divide-y divide-border">
                    {readings.map((reading) => (
                        <div key={reading.id} className="px-6 py-3.5 flex items-center justify-between hover:bg-surface-lighter/30 transition-colors">
                            <div className="flex-1 min-w-0 mr-4">
                                <p className="text-sm font-medium text-text-primary truncate">{reading.title}</p>
                                <div className="flex items-center gap-3 mt-0.5">
                                    <span className="text-[11px] text-text-muted font-mono">{reading.id}</span>
                                    <span className="text-[11px] text-text-muted">
                                        {new Date(reading.createdAt).toLocaleDateString('vi-VN', {
                                            day: '2-digit', month: '2-digit', year: 'numeric',
                                            hour: '2-digit', minute: '2-digit',
                                        })}
                                    </span>
                                </div>
                            </div>
                            <div className="shrink-0">
                                {actions(reading)}
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    )
}
