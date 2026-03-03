export default function ResultPanel({ result }) {
    if (!result) return null

    const { is_pass, score, criteria, feedback_message } = result
    const isPass = is_pass

    return (
        <div className={`animate-fade-in rounded-2xl border overflow-hidden ${isPass
                ? 'border-accent-green/30 bg-accent-green/5'
                : 'border-accent-red/30 bg-accent-red/5'
            }`}>
            {/* Header Banner */}
            <div className={`px-6 py-4 flex items-center justify-between ${isPass
                    ? 'bg-gradient-to-r from-accent-green/15 to-transparent'
                    : 'bg-gradient-to-r from-accent-red/15 to-transparent'
                }`}>
                <div className="flex items-center gap-3">
                    {isPass ? (
                        <div className="w-10 h-10 rounded-full bg-accent-green/20 flex items-center justify-center">
                            <svg className="w-6 h-6 text-accent-green" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                                <path strokeLinecap="round" strokeLinejoin="round" d="m4.5 12.75 6 6 9-13.5" />
                            </svg>
                        </div>
                    ) : (
                        <div className="w-10 h-10 rounded-full bg-accent-red/20 flex items-center justify-center">
                            <svg className="w-6 h-6 text-accent-red" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                                <path strokeLinecap="round" strokeLinejoin="round" d="M6 18 18 6M6 6l12 12" />
                            </svg>
                        </div>
                    )}
                    <div>
                        <h3 className={`text-lg font-bold ${isPass ? 'text-accent-green' : 'text-accent-red'}`}>
                            {isPass ? 'PASSED' : 'FAILED'}
                        </h3>
                        <p className="text-xs text-text-muted">Auto-check result</p>
                    </div>
                </div>

                {/* Score Badge */}
                <div className={`flex flex-col items-center px-4 py-2 rounded-xl ${isPass ? 'bg-accent-green/10' : 'bg-accent-red/10'
                    }`}>
                    <span className={`text-2xl font-extrabold ${isPass ? 'text-accent-green' : 'text-accent-red'}`}>
                        {score}
                    </span>
                    <span className="text-[10px] text-text-muted uppercase tracking-wider">Score</span>
                </div>
            </div>

            {/* Criteria Cards */}
            <div className="px-6 py-5 space-y-3">
                <h4 className="text-xs font-semibold text-text-muted uppercase tracking-wider mb-3">
                    Evaluation Criteria
                </h4>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <CriteriaCard label="Vocabulary" value={criteria.vocabulary} />
                    <CriteriaCard label="Grammar" value={criteria.grammar} />
                    <CriteriaCard label="Logic" value={criteria.logic} />
                    <CriteriaCard label="Length" value={criteria.length} />
                </div>
            </div>

            {/* Feedback Message */}
            <div className="px-6 pb-5">
                <div className="bg-surface-light/50 border border-border rounded-xl px-4 py-3">
                    <p className="text-sm text-text-secondary leading-relaxed">
                        <span className="text-text-muted text-xs font-semibold uppercase tracking-wider block mb-1">
                            Feedback
                        </span>
                        {feedback_message}
                    </p>
                </div>
            </div>
        </div>
    )
}

function CriteriaCard({ label, value }) {
    const isPass = value.toLowerCase().startsWith('pass')

    return (
        <div className={`rounded-xl border px-4 py-3 transition-colors duration-200 ${isPass
                ? 'border-accent-green/20 bg-accent-green/5 hover:bg-accent-green/10'
                : 'border-accent-red/20 bg-accent-red/5 hover:bg-accent-red/10'
            }`}>
            <div className="flex items-center gap-2 mb-1.5">
                {isPass ? (
                    <svg className="w-4 h-4 text-accent-green" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="m4.5 12.75 6 6 9-13.5" />
                    </svg>
                ) : (
                    <svg className="w-4 h-4 text-accent-red" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M6 18 18 6M6 6l12 12" />
                    </svg>
                )}
                <span className={`text-xs font-bold uppercase tracking-wider ${isPass ? 'text-accent-green' : 'text-accent-red'
                    }`}>
                    {label}
                </span>
            </div>
            <p className="text-xs text-text-secondary leading-relaxed">
                {value.replace(/^(Pass|Fail)\s*-\s*/i, '')}
            </p>
        </div>
    )
}
