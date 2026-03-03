import { useState } from 'react'
import { downloadJSON, rewriteReading, saveReading } from '../services/api.js'

export default function ActionButtons({ result, inputData, onRecheck, onEditJson }) {
    const [isRewriting, setIsRewriting] = useState(false)
    const [saved, setSaved] = useState(false)

    if (!result) return null

    const { is_pass, ai_corrected_version } = result

    const handleDownload = async () => {
        const data = ai_corrected_version || inputData
        const filename = `${inputData?.id || 'reading'}_checked.json`
        downloadJSON(data, filename)

        // Auto-save to mock database as "unused"
        if (!saved) {
            try {
                await saveReading(data)
                setSaved(true)
            } catch (err) {
                console.error('Failed to save reading:', err)
            }
        }
    }

    const handleAutoGenerate = async () => {
        setIsRewriting(true)
        try {
            const response = await rewriteReading(inputData)
            // After rewrite, trigger a re-check with the corrected data
            if (response.result?.ai_corrected_version) {
                onRecheck(response.result.ai_corrected_version)
            }
        } catch (err) {
            console.error('Rewrite failed:', err)
        } finally {
            setIsRewriting(false)
        }
    }

    if (is_pass) {
        return (
            <div className="animate-fade-in flex flex-col sm:flex-row gap-3">
                <button
                    onClick={handleDownload}
                    className="flex-1 flex items-center justify-center gap-2 py-3 px-5 bg-gradient-to-r from-accent-green to-emerald-600 text-white font-semibold rounded-xl hover:shadow-lg hover:shadow-accent-green/25 transition-all duration-200 hover:scale-[1.01] active:scale-[0.99] cursor-pointer"
                >
                    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 0 0 5.25 21h13.5A2.25 2.25 0 0 0 21 18.75V16.5M16.5 12 12 16.5m0 0L7.5 12m4.5 4.5V3" />
                    </svg>
                    Download JSON
                </button>
            </div>
        )
    }

    // Fail state — show Manual Edit + Auto Generate
    return (
        <div className="animate-fade-in flex flex-col sm:flex-row gap-3">
            <button
                onClick={() => onEditJson(inputData)}
                className="flex-1 flex items-center justify-center gap-2 py-3 px-5 bg-surface-lighter border border-border text-text-primary font-semibold rounded-xl hover:bg-surface-lighter/80 hover:border-primary/30 transition-all duration-200 hover:scale-[1.01] active:scale-[0.99] cursor-pointer"
            >
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="m16.862 4.487 1.687-1.688a1.875 1.875 0 1 1 2.652 2.652L10.582 16.07a4.5 4.5 0 0 1-1.897 1.13L6 18l.8-2.685a4.5 4.5 0 0 1 1.13-1.897l8.932-8.931Zm0 0L19.5 7.125M18 14v4.75A2.25 2.25 0 0 1 15.75 21H5.25A2.25 2.25 0 0 1 3 18.75V8.25A2.25 2.25 0 0 1 5.25 6H10" />
                </svg>
                Manual Edit
            </button>
            <button
                onClick={handleAutoGenerate}
                disabled={isRewriting}
                className="flex-1 flex items-center justify-center gap-2 py-3 px-5 bg-gradient-to-r from-accent-orange to-amber-600 text-white font-semibold rounded-xl hover:shadow-lg hover:shadow-accent-orange/25 transition-all duration-200 hover:scale-[1.01] active:scale-[0.99] disabled:opacity-60 disabled:cursor-not-allowed cursor-pointer"
            >
                {isRewriting ? (
                    <>
                        <div className="spinner" />
                        <span>AI Rewriting...</span>
                    </>
                ) : (
                    <>
                        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="M9.813 15.904 9 18.75l-.813-2.846a4.5 4.5 0 0 0-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 0 0 3.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 0 0 3.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 0 0-3.09 3.09ZM18.259 8.715 18 9.75l-.259-1.035a3.375 3.375 0 0 0-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 0 0 2.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 0 0 2.455 2.456L21.75 6l-1.036.259a3.375 3.375 0 0 0-2.455 2.456ZM16.894 20.567 16.5 21.75l-.394-1.183a2.25 2.25 0 0 0-1.423-1.423L13.5 18.75l1.183-.394a2.25 2.25 0 0 0 1.423-1.423l.394-1.183.394 1.183a2.25 2.25 0 0 0 1.423 1.423l1.183.394-1.183.394a2.25 2.25 0 0 0-1.423 1.423Z" />
                        </svg>
                        <span>Auto Generate (AI 9B)</span>
                    </>
                )}
            </button>
        </div>
    )
}
