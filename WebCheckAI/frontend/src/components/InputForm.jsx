import { useState } from 'react'

const SAMPLE_JSON = `{
  "id": "hsk3-reading-001",
  "level": 3,
  "title": "我的中国朋友",
  "content": "我来中国已经两年了。刚来的时候...",
  "audioUrl": "/audio/hsk3-reading-001.mp3",
  "focusWords": ["已经", "刚", "认识"],
  "questions": [
    {
      "type": "detail",
      "question": "作者来中国多长时间了？",
      "options": ["一年", "两年", "三年", "半年"],
      "correctIndex": 1,
      "explanation": "文章开头说'我来中国已经两年了'。"
    }
  ]
}`

export default function InputForm({ onAddToQueue, isProcessing, selectedModel, onModelChange }) {
    const [jsonText, setJsonText] = useState('')
    const [hskLevel, setHskLevel] = useState(3)
    const [error, setError] = useState('')

    const handleSend = (e) => {
        e.preventDefault()
        setError('')

        let parsed
        try {
            parsed = JSON.parse(jsonText)
        } catch {
            setError('Invalid JSON format.')
            return
        }

        if (!parsed.content || typeof parsed.content !== 'string') {
            setError('Missing or invalid "content" field.')
            return
        }
        if (!parsed.id) {
            setError('Missing "id" field.')
            return
        }

        parsed.level = hskLevel
        if (!parsed.title) parsed.title = 'Untitled'
        if (!parsed.questions) parsed.questions = []
        if (!parsed.focusWords) parsed.focusWords = []

        onAddToQueue(parsed)
        setJsonText('')
        setError('')
    }

    const handleLoadSample = () => {
        setJsonText(SAMPLE_JSON)
        setHskLevel(3)
        setError('')
    }

    const disabled = isProcessing

    return (
        <form onSubmit={handleSend} className="space-y-4">
            {/* HSK Level */}
            <div className="flex items-center gap-3">
                <label className="text-xs font-semibold text-text-muted uppercase tracking-wider">HSK</label>
                <div className="flex gap-1">
                    {[1, 2, 3, 4, 5].map((level) => (
                        <button
                            key={level}
                            type="button"
                            disabled={disabled}
                            onClick={() => setHskLevel(level)}
                            className={`w-9 h-9 rounded-lg text-xs font-bold transition-all duration-200 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed ${hskLevel === level
                                ? 'bg-primary text-white shadow-lg shadow-primary/25 scale-105'
                                : 'bg-surface-lighter text-text-secondary hover:text-text-primary'
                                }`}
                        >
                            {level}
                        </button>
                    ))}
                </div>
                <span className="text-[10px] text-text-muted">
                    {selectedModel === 'auto'
                        ? (hskLevel <= 3 ? '→ Auto: 1.5B' : '→ Auto: 7B')
                        : `→ Force: ${selectedModel.toUpperCase()}`
                    }
                </span>
            </div>

            {/* Model Selector */}
            <div className="flex items-center gap-3">
                <label className="text-xs font-semibold text-text-muted uppercase tracking-wider">Model</label>
                <div className="flex gap-1">
                    {[{ key: 'auto', label: 'Auto' }, { key: '1.5b', label: '1.5B' }, { key: '7b', label: '7B' }].map(({ key, label }) => (
                        <button
                            key={key}
                            type="button"
                            disabled={disabled}
                            onClick={() => onModelChange(key)}
                            className={`px-3 h-8 rounded-lg text-[11px] font-bold transition-all duration-200 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed ${selectedModel === key
                                ? 'bg-accent-orange text-white shadow-lg shadow-accent-orange/25 scale-105'
                                : 'bg-surface-lighter text-text-secondary hover:text-text-primary'
                                }`}
                        >
                            {label}
                        </button>
                    ))}
                </div>
            </div>

            {/* Textarea */}
            <div>
                <div className="flex items-center justify-between mb-1.5">
                    <label className="text-xs font-semibold text-text-muted uppercase tracking-wider">Input JSON</label>
                    <button type="button" onClick={handleLoadSample} disabled={disabled} className="text-[11px] text-primary-light hover:text-primary transition-colors cursor-pointer disabled:opacity-40">
                        Load Sample
                    </button>
                </div>
                <textarea
                    value={jsonText}
                    onChange={(e) => { setJsonText(e.target.value); setError('') }}
                    placeholder='Paste Reading JSON here...'
                    rows={12}
                    disabled={disabled}
                    className="w-full bg-surface border border-border rounded-xl px-3 py-2.5 text-xs text-text-primary font-mono leading-relaxed resize-y focus:outline-none focus:ring-2 focus:ring-primary/40 focus:border-primary/60 placeholder-text-muted transition-all disabled:opacity-40 disabled:cursor-not-allowed"
                    spellCheck={false}
                />
            </div>

            {/* Error */}
            {error && (
                <div className="flex items-center gap-2 bg-accent-red/10 border border-accent-red/20 rounded-lg px-3 py-2 animate-fade-in">
                    <svg className="w-4 h-4 text-accent-red shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126ZM12 15.75h.007v.008H12v-.008Z" />
                    </svg>
                    <p className="text-xs text-accent-red">{error}</p>
                </div>
            )}

            {/* Send Button */}
            <button
                type="submit"
                disabled={disabled || !jsonText.trim()}
                className="w-full py-2.5 px-4 bg-gradient-to-r from-primary to-primary-dark text-white font-semibold rounded-xl text-sm transition-all duration-200 hover:shadow-lg hover:shadow-primary/25 hover:scale-[1.01] active:scale-[0.99] disabled:opacity-40 disabled:hover:scale-100 disabled:cursor-not-allowed flex items-center justify-center gap-2 cursor-pointer"
            >
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M12 4.5v15m7.5-7.5h-15" />
                </svg>
                Send to Queue
            </button>
        </form>
    )
}
