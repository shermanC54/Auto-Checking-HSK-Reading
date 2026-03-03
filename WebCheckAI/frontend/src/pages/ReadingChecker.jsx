import { useState, useRef, useCallback } from 'react'
import InputForm from '../components/InputForm.jsx'
import QueuePanel from '../components/QueuePanel.jsx'
import ResultTabs from '../components/ResultTabs.jsx'
import { checkReadingWithPolling } from '../services/api.js'

let _queueIdCounter = 0

function formatElapsed(seconds) {
    const m = Math.floor(seconds / 60)
    const s = seconds % 60
    return m > 0 ? `${m}m ${s}s` : `${s}s`
}

export default function ReadingChecker() {
    const [pendingQueue, setPendingQueue] = useState([])
    const [isProcessing, setIsProcessing] = useState(false)
    const [currentIndex, setCurrentIndex] = useState(0)
    const [passedList, setPassedList] = useState([])
    const [failedList, setFailedList] = useState([])
    const [selectedModel, setSelectedModel] = useState('auto')
    const [elapsed, setElapsed] = useState(0)  // Seconds elapsed for current item

    const queueRef = useRef([])

    const handleAddToQueue = useCallback((parsedData) => {
        const item = { ...parsedData, _queueId: `q-${++_queueIdCounter}` }
        setPendingQueue(prev => {
            const next = [...prev, item]
            queueRef.current = next
            return next
        })
    }, [])

    const handleRemoveItem = useCallback((queueId) => {
        setPendingQueue(prev => {
            const next = prev.filter(item => item._queueId !== queueId)
            queueRef.current = next
            return next
        })
    }, [])

    const handleStartProcessing = useCallback(async () => {
        const queue = [...queueRef.current]
        if (queue.length === 0) return

        setIsProcessing(true)
        setCurrentIndex(0)

        for (let i = 0; i < queue.length; i++) {
            setCurrentIndex(i)
            setElapsed(0)
            const item = queue[i]

            try {
                const payload = { ...item, selectedModel }

                // Use polling-based API
                const response = await checkReadingWithPolling(
                    payload,
                    (secs) => setElapsed(secs)  // Progress callback
                )

                const result = response.result

                if (result.is_pass) {
                    setPassedList(prev => [...prev, { inputData: item, result }])
                } else {
                    setFailedList(prev => [...prev, { inputData: item, result }])
                }
            } catch (err) {
                setFailedList(prev => [...prev, {
                    inputData: item,
                    result: {
                        is_pass: false,
                        overall_score: 0,
                        feedback_message: `API Error: ${err.message}`,
                    }
                }])
            }
        }

        setPendingQueue([])
        queueRef.current = []
        setIsProcessing(false)
        setCurrentIndex(0)
        setElapsed(0)
    }, [selectedModel])

    const handleRecheck = useCallback(async (failedId, correctedData) => {
        setFailedList(prev => prev.filter(item => item.inputData.id !== failedId))
        setElapsed(0)

        try {
            const payload = { ...correctedData, selectedModel }
            const response = await checkReadingWithPolling(
                payload,
                (secs) => setElapsed(secs)
            )
            const result = response.result

            if (result.is_pass) {
                setPassedList(prev => [...prev, { inputData: correctedData, result }])
            } else {
                setFailedList(prev => [...prev, { inputData: correctedData, result }])
            }
        } catch (err) {
            setFailedList(prev => [...prev, {
                inputData: correctedData,
                result: {
                    is_pass: false,
                    overall_score: 0,
                    feedback_message: `Re-check failed: ${err.message}`,
                }
            }])
        }
        setElapsed(0)
    }, [selectedModel])

    const totalProcessed = passedList.length + failedList.length

    return (
        <div className="max-w-7xl mx-auto px-4 py-6 h-[calc(100vh-8rem)]">
            <div className="mb-5 flex items-center justify-between">
                <div>
                    <h2 className="text-xl font-bold text-text-primary">Reading Checker</h2>
                    <p className="text-xs text-text-muted">Add JSONs to queue → batch check → review results</p>
                </div>
                {totalProcessed > 0 && (
                    <div className="flex gap-3 text-xs">
                        <span className="flex items-center gap-1 text-accent-green font-semibold">
                            <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}><path strokeLinecap="round" strokeLinejoin="round" d="m4.5 12.75 6 6 9-13.5" /></svg>
                            {passedList.length} passed
                        </span>
                        <span className="flex items-center gap-1 text-accent-red font-semibold">
                            <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}><path strokeLinecap="round" strokeLinejoin="round" d="M6 18 18 6M6 6l12 12" /></svg>
                            {failedList.length} failed
                        </span>
                    </div>
                )}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-[1fr_280px_1fr] gap-4 h-[calc(100%-4rem)]">
                <div className="bg-surface-light border border-border rounded-2xl p-5 overflow-y-auto">
                    <InputForm
                        onAddToQueue={handleAddToQueue}
                        isProcessing={isProcessing}
                        selectedModel={selectedModel}
                        onModelChange={setSelectedModel}
                    />
                </div>

                <QueuePanel
                    pendingQueue={pendingQueue}
                    isProcessing={isProcessing}
                    currentIndex={currentIndex}
                    onStartProcessing={handleStartProcessing}
                    onRemoveItem={handleRemoveItem}
                    elapsed={elapsed}
                />

                <ResultTabs
                    passedList={passedList}
                    failedList={failedList}
                    onRecheck={handleRecheck}
                />
            </div>
        </div>
    )
}
