import { useState } from 'react'
import { downloadJSON, rewriteReading, saveReading } from '../services/api.js'


/* ═══════════════════════════════════════════════════════════════
   ResultTabs — v3.1 Rich Audit Panel
   Shows PASS/FAIL badge, overall score, risk flags,
   paragraph summaries, 5 criteria with evidence, and actions.
   ═══════════════════════════════════════════════════════════════ */

export default function ResultTabs({ passedList, failedList, onRecheck }) {
    const [activeTab, setActiveTab] = useState('passed')

    return (
        <div className="bg-surface-light border border-border rounded-2xl overflow-hidden flex flex-col h-full">
            {/* Tab Header */}
            <div className="flex border-b border-border">
                <button
                    onClick={() => setActiveTab('passed')}
                    className={`flex-1 py-3 px-4 text-xs font-bold uppercase tracking-wider transition-all cursor-pointer flex items-center justify-center gap-2 ${activeTab === 'passed'
                        ? 'text-accent-green border-b-2 border-accent-green bg-accent-green/5'
                        : 'text-text-muted hover:text-text-secondary'
                        }`}
                >
                    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="m4.5 12.75 6 6 9-13.5" />
                    </svg>
                    Passed ({passedList.length})
                </button>
                <button
                    onClick={() => setActiveTab('failed')}
                    className={`flex-1 py-3 px-4 text-xs font-bold uppercase tracking-wider transition-all cursor-pointer flex items-center justify-center gap-2 ${activeTab === 'failed'
                        ? 'text-accent-red border-b-2 border-accent-red bg-accent-red/5'
                        : 'text-text-muted hover:text-text-secondary'
                        }`}
                >
                    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126ZM12 15.75h.007v.008H12v-.008Z" />
                    </svg>
                    Failed ({failedList.length})
                </button>
            </div>

            {/* Tab Content — strict conditional rendering, NOT ternary */}
            <div className="flex-1 overflow-y-auto min-h-0">
                {activeTab === 'passed' && (
                    <ItemList key="tab-passed" items={passedList} type="passed" onRecheck={onRecheck} />
                )}
                {activeTab === 'failed' && (
                    <ItemList key="tab-failed" items={failedList} type="failed" onRecheck={onRecheck} />
                )}
            </div>
        </div>
    )
}


/* ─── Item List ──────────────────────────────────────── */

function ItemList({ items, type, onRecheck }) {
    if (items.length === 0) {
        const isPassed = type === 'passed'
        return (
            <div className="flex flex-col items-center justify-center py-10 text-center px-4">
                <svg className="w-10 h-10 text-text-muted/40 mb-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                    {isPassed ? (
                        <path strokeLinecap="round" strokeLinejoin="round" d="m4.5 12.75 6 6 9-13.5" />
                    ) : (
                        <path strokeLinecap="round" strokeLinejoin="round" d="M9 12.75 11.25 15 15 9.75M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0Z" />
                    )}
                </svg>
                <p className="text-xs text-text-muted">
                    {isPassed ? 'No passed items yet' : 'No failed items — great job!'}
                </p>
            </div>
        )
    }

    return (
        <div className="divide-y divide-border">
            {items.map((item) => (
                <ResultItem key={item.inputData.id} item={item} type={type} onRecheck={onRecheck} />
            ))}
        </div>
    )
}


/* ═══════════════════════════════════════════════════════════════
   ResultItem — Expandable item with full v3.1 audit panel
   ═══════════════════════════════════════════════════════════════ */

function ResultItem({ item, type, onRecheck }) {
    const [expanded, setExpanded] = useState(false)
    const [isRewriting, setIsRewriting] = useState(false)
    const [saved, setSaved] = useState(false)

    const r = item.result
    const score = r.overall_score ?? 0
    const isPassed = type === 'passed'

    const handleDownload = async () => {
        const data = r.ai_corrected_version || item.inputData
        downloadJSON(data, `${item.inputData.id}.json`)
        if (!saved) {
            try {
                await saveReading(data)
                setSaved(true)
            } catch (err) {
                console.error('Save failed:', err)
            }
        }
    }

    const handleAutoGenerate = async () => {
        setIsRewriting(true)
        try {
            const response = await rewriteReading(item.inputData)
            if (response.result?.ai_corrected_version) {
                onRecheck(item.inputData.id, response.result.ai_corrected_version)
            }
        } catch (err) {
            console.error('Rewrite failed:', err)
        } finally {
            setIsRewriting(false)
        }
    }

    return (
        <div className="px-4 py-3">
            {/* Collapsed Row */}
            <div className="flex items-center gap-3">
                {/* Status Icon */}
                <div className={`w-7 h-7 rounded-full flex items-center justify-center shrink-0 ${isPassed ? 'bg-accent-green/15' : 'bg-accent-red/15'}`}>
                    {isPassed ? (
                        <svg className="w-4 h-4 text-accent-green" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="m4.5 12.75 6 6 9-13.5" />
                        </svg>
                    ) : (
                        <svg className="w-4 h-4 text-accent-red" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="M6 18 18 6M6 6l12 12" />
                        </svg>
                    )}
                </div>

                {/* Title & ID */}
                <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                        <p className="text-xs font-medium text-text-primary truncate">{item.inputData.title}</p>
                        {isPassed && !saved && (
                            <span className="text-[9px] font-bold bg-accent-orange text-white px-1.5 py-0.5 rounded-full uppercase">New</span>
                        )}
                    </div>
                    <span className="text-[10px] text-text-muted font-mono">{item.inputData.id} · Score: {score}</span>
                </div>

                {/* Expand Toggle */}
                <button
                    onClick={() => setExpanded(!expanded)}
                    className="shrink-0 text-text-muted hover:text-text-primary transition-colors cursor-pointer p-1"
                >
                    <svg className={`w-4 h-4 transition-transform duration-200 ${expanded ? 'rotate-180' : ''}`} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="m19.5 8.25-7.5 7.5-7.5-7.5" />
                    </svg>
                </button>
            </div>

            {/* Expanded Audit Panel */}
            {expanded && (
                <div className="mt-3 ml-10 animate-fade-in space-y-3">
                    <AuditPanel
                        result={r}
                        isPassed={isPassed}
                        saved={saved}
                        isRewriting={isRewriting}
                        onDownload={handleDownload}
                        onAutoGenerate={handleAutoGenerate}
                    />
                </div>
            )}
        </div>
    )
}


/* ═══════════════════════════════════════════════════════════════
   AuditPanel — The full v3.1 rich audit display
   Sections: A) Header  B) Risk Flags  C) Paragraph Summaries
             D) Criteria Grid  E) Action Footer
   ═══════════════════════════════════════════════════════════════ */

function AuditPanel({ result, isPassed, saved, isRewriting, onDownload, onAutoGenerate }) {
    const r = result
    const score = r.overall_score ?? 0
    const hasAiResult = r.coherence != null
    const hasRuleErrors = r.rule_errors && r.rule_errors.length > 0
    const riskFlags = r.risk_flags

    const hasRisks = riskFlags && (
        riskFlags.repetition_detected ||
        (riskFlags.irrelevant_paragraph_index?.length > 0) ||
        (riskFlags.ambiguous_question_index?.length > 0)
    )

    return (
        <div className="space-y-2.5">
            {/* ─── A) Header: Status Badge + Overall Score ─── */}
            <div className="flex items-center justify-between bg-surface/60 border border-border rounded-xl px-3 py-2.5">
                <div className="flex items-center gap-2.5">
                    {/* PASS / FAIL Badge */}
                    <span className={`text-[11px] font-black uppercase tracking-widest px-3 py-1 rounded-md ${isPassed
                        ? 'bg-green-500/15 text-green-400 border border-green-500/25'
                        : 'bg-red-500/15 text-red-400 border border-red-500/25'
                        }`}>
                        {isPassed ? '✓ PASS' : '✗ FAIL'}
                    </span>

                    {/* Confidence */}
                    {r.confidence != null && (
                        <span className="text-[9px] text-text-muted font-mono bg-surface-lighter/50 px-2 py-0.5 rounded-full">
                            Confidence: {r.confidence}/10
                        </span>
                    )}
                </div>

                {/* Overall Score */}
                <div className="text-right">
                    <div className="text-[9px] text-text-muted uppercase font-semibold tracking-wide">Overall</div>
                    <div className={`text-lg font-black leading-none ${score >= 8 ? 'text-green-400' : score >= 5 ? 'text-amber-400' : 'text-red-400'}`}>
                        {score}<span className="text-[10px] font-medium text-text-muted">/10</span>
                    </div>
                </div>
            </div>

            {/* ─── B) Risk Flags Alert ─── */}
            {hasRisks && <RiskFlagsBanner riskFlags={riskFlags} />}

            {/* ─── Rule-based Errors (pre-filter) ─── */}
            {hasRuleErrors && (
                <div className="bg-red-500/5 border border-red-500/15 rounded-xl px-3 py-2.5 space-y-1.5">
                    <div className="flex items-center gap-1.5">
                        <svg className="w-3.5 h-3.5 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126ZM12 15.75h.007v.008H12v-.008Z" />
                        </svg>
                        <span className="text-[10px] font-bold text-red-400 uppercase tracking-wide">Rule Violations</span>
                    </div>
                    <ul className="text-[10px] text-text-secondary space-y-0.5">
                        {r.rule_errors.map((err, i) => (
                            <li key={i} className="flex gap-1.5">
                                <span className="text-red-400 shrink-0">•</span>
                                <span>{err}</span>
                            </li>
                        ))}
                    </ul>
                </div>
            )}

            {/* ─── C) Paragraph Summaries ─── */}
            {r.paragraph_summaries?.length > 0 && (
                <ParagraphSummaries summaries={r.paragraph_summaries} />
            )}

            {/* ─── D) Criteria Grid ─── */}
            {hasAiResult && <CriteriaGrid result={r} />}

            {/* ─── Feedback Message ─── */}
            {r.feedback_message && !hasRuleErrors && (
                <div className="bg-surface/60 border border-border rounded-xl px-3 py-2 text-[10px] text-text-secondary leading-relaxed whitespace-pre-line">
                    {r.feedback_message}
                </div>
            )}

            {/* ─── E) Action Footer ─── */}
            <ActionFooter
                isPassed={isPassed}
                saved={saved}
                isRewriting={isRewriting}
                onDownload={onDownload}
                onAutoGenerate={onAutoGenerate}
            />
        </div>
    )
}


/* ─── Risk Flags Banner ──────────────────────────────── */

function RiskFlagsBanner({ riskFlags }) {
    return (
        <div className="bg-red-500/5 border border-red-500/20 rounded-xl px-3 py-2.5">
            <div className="flex items-center gap-1.5 mb-1.5">
                <svg className="w-3.5 h-3.5 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126ZM12 15.75h.007v.008H12v-.008Z" />
                </svg>
                <span className="text-[10px] font-bold text-red-400 uppercase tracking-wide">Risk Flags Detected</span>
            </div>
            <div className="flex flex-wrap gap-1.5">
                {riskFlags.repetition_detected && (
                    <FlagBadge color="red" text="⟳ REPETITION DETECTED" />
                )}
                {riskFlags.irrelevant_paragraph_index?.map((idx) => (
                    <FlagBadge key={`irr-${idx}`} color="red" text={`Irrelevant ¶${idx}`} />
                ))}
                {riskFlags.ambiguous_question_index?.map((idx) => (
                    <FlagBadge key={`amb-${idx}`} color="amber" text={`Ambiguous Q${idx}`} />
                ))}
            </div>
        </div>
    )
}

function FlagBadge({ color, text }) {
    const styles = color === 'red'
        ? 'bg-red-500/15 text-red-400 border-red-500/20'
        : 'bg-amber-500/15 text-amber-400 border-amber-500/20'

    return (
        <span className={`${styles} border px-2 py-0.5 rounded-full text-[9px] font-bold`}>
            {text}
        </span>
    )
}


/* ─── Paragraph Summaries ─────────────────────────────── */

function ParagraphSummaries({ summaries }) {
    return (
        <div className="bg-indigo-500/4 border border-indigo-500/12 rounded-xl px-3 py-2.5">
            <div className="flex items-center gap-1.5 mb-1.5">
                <svg className="w-3.5 h-3.5 text-indigo-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M3.75 6.75h16.5M3.75 12h16.5m-16.5 5.25H12" />
                </svg>
                <span className="text-[10px] font-bold text-indigo-400 uppercase tracking-wide">Paragraph Summaries</span>
            </div>
            <ol className="text-[10px] text-text-secondary space-y-1 list-decimal list-inside leading-relaxed">
                {summaries.map((s, i) => (
                    <li key={i} className="pl-0.5">{s}</li>
                ))}
            </ol>
        </div>
    )
}


/* ─── Criteria Grid (5 evaluation dimensions) ─────────── */

const CRITERIA_CONFIG = [
    { key: 'coherence', label: 'Coherence', icon: '🔗', weight: '25%' },
    { key: 'vocabulary', label: 'Vocabulary', icon: '📝', weight: '25%' },
    { key: 'grammar', label: 'Grammar', icon: '📐', weight: '20%' },
    { key: 'question_quality', label: 'Questions', icon: '❓', weight: '20%' },
    { key: 'naturalness', label: 'Naturalness', icon: '🌊', weight: '10%' },
]

function CriteriaGrid({ result }) {
    return (
        <div className="space-y-1.5">
            {CRITERIA_CONFIG.map(({ key, label, icon, weight }) => {
                const data = result[key]
                if (!data) return null
                return (
                    <CriterionCard
                        key={key}
                        icon={icon}
                        label={label}
                        weight={weight}
                        score={data.score ?? 0}
                        errorLevel={data.error_level}
                        reason={data.reason || data.evidence}
                        quote={data.quote}
                    />
                )
            })}
        </div>
    )
}


/* ─── Single Criterion Card ───────────────────────────── */

function CriterionCard({ icon, label, weight, score, errorLevel, reason, quote }) {
    let borderColor, bgColor, scoreColor, barColor
    if (score >= 8) {
        borderColor = 'border-green-500/20'
        bgColor = 'bg-green-500/4'
        scoreColor = 'text-green-400'
        barColor = 'bg-green-500'
    } else if (score >= 5) {
        borderColor = 'border-amber-500/20'
        bgColor = 'bg-amber-500/4'
        scoreColor = 'text-amber-400'
        barColor = 'bg-amber-500'
    } else {
        borderColor = 'border-red-500/20'
        bgColor = 'bg-red-500/4'
        scoreColor = 'text-red-400'
        barColor = 'bg-red-500'
    }

    const pct = Math.min(100, Math.max(0, score * 10))

    // Error level badge config
    const levelBadge = {
        none: { text: '✅ None', cls: 'bg-green-500/15 text-green-400' },
        minor: { text: '⚠️ Minor', cls: 'bg-amber-500/15 text-amber-400' },
        major: { text: '❌ Major', cls: 'bg-red-500/15 text-red-400' },
    }
    const badge = levelBadge[errorLevel] || levelBadge.major

    return (
        <div className={`${bgColor} border ${borderColor} rounded-xl px-3 py-2`}>
            {/* Header row: name, weight, error badge, score */}
            <div className="flex items-center justify-between mb-1">
                <div className="flex items-center gap-1.5">
                    <span className="text-xs">{icon}</span>
                    <span className={`text-[10px] font-bold uppercase tracking-wide ${scoreColor}`}>{label}</span>
                    <span className="text-[8px] text-text-muted font-mono">({weight})</span>
                    <span className={`text-[8px] px-1.5 py-0.5 rounded-full font-semibold ${badge.cls}`}>
                        {badge.text}
                    </span>
                </div>
                <span className={`text-xs font-black font-mono ${scoreColor}`}>
                    {score}<span className="text-[9px] font-medium text-text-muted">/10</span>
                </span>
            </div>

            {/* Score Bar */}
            <div className="h-1 bg-surface-lighter/30 rounded-full overflow-hidden mb-1.5">
                <div
                    className={`h-full ${barColor} rounded-full transition-all duration-500`}
                    style={{ width: `${pct}%` }}
                />
            </div>

            {/* Reason (translated Vietnamese analysis) */}
            {reason && reason !== 'N/A' && (
                <p className="text-[9px] text-text-secondary leading-relaxed mb-1">
                    <span className="font-semibold text-text-primary">Nhận xét: </span>
                    {reason}
                </p>
            )}

            {/* Quote (original Chinese from the article) */}
            {quote && quote !== '无' && quote.length > 0 && (
                <div className="border-l-2 border-blue-400/40 pl-2 mt-1">
                    <p className="text-[9px] text-blue-300/80 italic leading-relaxed">
                        「{quote}」
                    </p>
                </div>
            )}
        </div>
    )
}


/* ─── Action Footer ───────────────────────────────────── */

function ActionFooter({ isPassed, saved, isRewriting, onDownload, onAutoGenerate }) {
    if (isPassed) {
        return (
            <button
                onClick={onDownload}
                className="w-full flex items-center justify-center gap-1.5 py-2 px-3 bg-gradient-to-r from-green-600 to-emerald-600 text-white text-[11px] font-semibold rounded-lg hover:shadow-lg hover:shadow-green-500/20 transition-all cursor-pointer"
            >
                <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 0 0 5.25 21h13.5A2.25 2.25 0 0 0 21 18.75V16.5M16.5 12 12 16.5m0 0L7.5 12m4.5 4.5V3" />
                </svg>
                {saved ? '✓ Saved & Downloaded' : 'Download JSON'}
            </button>
        )
    }

    return (
        <div className="flex gap-2">
            <button
                onClick={onAutoGenerate}
                disabled={isRewriting}
                className="flex-1 flex items-center justify-center gap-1.5 py-2 px-3 bg-gradient-to-r from-accent-orange to-amber-600 text-white text-[11px] font-semibold rounded-lg hover:shadow-lg hover:shadow-orange-500/20 transition-all disabled:opacity-50 cursor-pointer disabled:cursor-not-allowed"
            >
                {isRewriting ? (
                    <><div className="spinner" /><span>Rewriting...</span></>
                ) : (
                    <>
                        <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="M9.813 15.904 9 18.75l-.813-2.846a4.5 4.5 0 0 0-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 0 0 3.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 0 0 3.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 0 0-3.09 3.09ZM18.259 8.715 18 9.75l-.259-1.035a3.375 3.375 0 0 0-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 0 0 2.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 0 0 2.455 2.456L21.75 6l-1.036.259a3.375 3.375 0 0 0-2.455 2.456Z" />
                        </svg>
                        <span>Auto Generate (AI)</span>
                    </>
                )}
            </button>
        </div>
    )
}
