function formatElapsed(seconds) {
    const m = Math.floor(seconds / 60)
    const s = seconds % 60
    return m > 0 ? `${m}m ${s}s` : `${s}s`
}

export default function QueuePanel({ pendingQueue, isProcessing, currentIndex, onStartProcessing, onRemoveItem, elapsed = 0 }) {
    const total = pendingQueue.length
    const isEmpty = total === 0

    return (
        <div className="bg-surface-light border border-border rounded-2xl overflow-hidden flex flex-col h-full">
            {/* Header */}
            <div className="px-4 py-3 border-b border-border flex items-center justify-between">
                <div className="flex items-center gap-2">
                    <div className="w-7 h-7 rounded-lg bg-accent-blue/10 flex items-center justify-center">
                        <svg className="w-4 h-4 text-accent-blue" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="M3.75 12h16.5m-16.5 3.75h16.5M3.75 19.5h16.5M5.625 4.5h12.75a1.875 1.875 0 0 1 0 3.75H5.625a1.875 1.875 0 0 1 0-3.75Z" />
                        </svg>
                    </div>
                    <h3 className="text-sm font-bold text-text-primary">Pending Queue</h3>
                </div>
                <span className="text-xs font-bold bg-accent-blue/10 text-accent-blue px-2 py-0.5 rounded-full">
                    {total}
                </span>
            </div>

            {/* Queue List */}
            <div className="flex-1 overflow-y-auto min-h-0">
                {isEmpty && !isProcessing && (
                    <div className="flex flex-col items-center justify-center py-10 text-center px-4">
                        <svg className="w-10 h-10 text-text-muted/40 mb-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 0 0-3.375-3.375h-1.5A1.125 1.125 0 0 1 13.5 7.125v-1.5a3.375 3.375 0 0 0-3.375-3.375H8.25m2.25 0H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 0 0-9-9Z" />
                        </svg>
                        <p className="text-xs text-text-muted">Queue is empty</p>
                        <p className="text-[10px] text-text-muted/60 mt-0.5">Add JSONs using the input form</p>
                    </div>
                )}

                {!isEmpty && (
                    <div className="divide-y divide-border">
                        {pendingQueue.map((item, index) => {
                            const isCurrent = isProcessing && index === currentIndex
                            return (
                                <div
                                    key={item._queueId}
                                    className={`px-4 py-2.5 flex items-center gap-3 transition-colors ${isCurrent ? 'bg-primary/5 border-l-2 border-l-primary' : ''
                                        }`}
                                >
                                    {/* Status icon */}
                                    <div className="shrink-0">
                                        {isCurrent ? (
                                            <div className="spinner" />
                                        ) : (
                                            <span className="text-[10px] font-mono text-text-muted w-5 text-center block">{index + 1}</span>
                                        )}
                                    </div>

                                    {/* Info */}
                                    <div className="flex-1 min-w-0">
                                        <p className="text-xs font-medium text-text-primary truncate">{item.title || item.id}</p>
                                        <span className="text-[10px] text-text-muted">HSK {item.level}</span>
                                        {isCurrent && elapsed > 0 && (
                                            <span className="text-[10px] text-primary-light font-mono animate-pulse">
                                                AI is thinking... ({formatElapsed(elapsed)})
                                            </span>
                                        )}
                                    </div>

                                    {/* Remove button (only when not processing) */}
                                    {!isProcessing && (
                                        <button
                                            onClick={() => onRemoveItem(item._queueId)}
                                            className="shrink-0 text-text-muted hover:text-accent-red transition-colors cursor-pointer p-0.5"
                                            title="Remove"
                                        >
                                            <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                                                <path strokeLinecap="round" strokeLinejoin="round" d="M6 18 18 6M6 6l12 12" />
                                            </svg>
                                        </button>
                                    )}
                                </div>
                            )
                        })}
                    </div>
                )}
            </div>

            {/* Progress Bar (during processing) */}
            {isProcessing && total > 0 && (
                <div className="px-4 py-2 border-t border-border">
                    <div className="flex items-center justify-between mb-1">
                        <span className="text-[10px] text-text-muted">Processing</span>
                        <span className="text-[10px] font-bold text-primary-light">{currentIndex + 1} / {total}</span>
                    </div>
                    <div className="w-full h-1.5 bg-surface-lighter rounded-full overflow-hidden">
                        <div
                            className="h-full bg-gradient-to-r from-primary to-primary-light rounded-full transition-all duration-500"
                            style={{ width: `${((currentIndex + 1) / total) * 100}%` }}
                        />
                    </div>
                </div>
            )}

            {/* Start Button */}
            <div className="px-4 py-3 border-t border-border">
                <button
                    onClick={onStartProcessing}
                    disabled={isEmpty || isProcessing}
                    className="w-full py-2.5 px-4 bg-gradient-to-r from-accent-green to-emerald-600 text-white font-semibold rounded-xl text-sm transition-all duration-200 hover:shadow-lg hover:shadow-accent-green/25 hover:scale-[1.01] active:scale-[0.99] disabled:opacity-40 disabled:hover:scale-100 disabled:cursor-not-allowed flex items-center justify-center gap-2 cursor-pointer"
                >
                    {isProcessing ? (
                        <>
                            <div className="spinner" />
                            <span>Processing...</span>
                        </>
                    ) : (
                        <>
                            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                                <path strokeLinecap="round" strokeLinejoin="round" d="M5.25 5.653c0-.856.917-1.398 1.667-.986l11.54 6.347a1.125 1.125 0 0 1 0 1.972l-11.54 6.347a1.125 1.125 0 0 1-1.667-.986V5.653Z" />
                            </svg>
                            <span>Check Reading ({total})</span>
                        </>
                    )}
                </button>
            </div>
        </div>
    )
}
