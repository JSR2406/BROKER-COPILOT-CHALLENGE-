import React from 'react';
import { useTextToSpeech } from '../../hooks/useTextToSpeech';
import './QA.css';

interface MessageBubbleProps {
    type: 'user' | 'assistant';
    content: string;
    timestamp: string;
    confidence?: number;
    sources?: any[];
}

export const MessageBubble: React.FC<MessageBubbleProps> = ({
    type,
    content,
    timestamp,
    confidence,
    sources,
}) => {
    const { speak, stop, isSpeaking, isSupported: ttsSupported } = useTextToSpeech();

    const handleSpeak = () => {
        if (isSpeaking) {
            stop();
        } else {
            speak(content);
        }
    };

    return (
        <div className={`message-bubble ${type}`}>
            <div className="message-content">
                <p>{content}</p>
            </div>

            {confidence !== undefined && (
                <div className="message-metadata">
                    <div className="confidence-bar">
                        <div className="confidence-label">
                            Confidence: {confidence}%
                        </div>
                        <div className="confidence-track">
                            <div
                                className="confidence-fill"
                                style={{
                                    width: `${confidence}%`,
                                    backgroundColor: confidence >= 85 ? '#10b981' : confidence >= 70 ? '#f59e0b' : '#ef4444'
                                }}
                            ></div>
                        </div>
                    </div>
                </div>
            )}

            {sources && sources.length > 0 && (
                <div className="message-sources">
                    <span className="sources-label">Sources:</span>
                    {sources.map((source, idx) => (
                        <span key={idx} className="source-tag">
                            {source.system} ({source.type})
                        </span>
                    ))}
                </div>
            )}

            <div className="message-footer">
                <div className="message-timestamp">
                    {new Date(timestamp).toLocaleTimeString()}
                </div>
                {type === 'assistant' && ttsSupported && (
                    <button
                        className={`speak-btn ${isSpeaking ? 'speaking' : ''}`}
                        onClick={handleSpeak}
                        title={isSpeaking ? "Stop speaking" : "Listen to response"}
                    >
                        {isSpeaking ? '⏹️' : '🔊'}
                    </button>
                )}
            </div>
        </div>
    );
};
