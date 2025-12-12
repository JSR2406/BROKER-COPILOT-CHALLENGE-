import React, { useState, useRef, useEffect } from 'react';
import { useQA } from '../../hooks/useQA';
import { useVoiceRecognition } from '../../hooks/useVoiceRecognition';
import { MessageBubble } from './MessageBubble';
import { Loading } from '../Common/Loading';
import './QA.css';

export const QAChat: React.FC = () => {
    const [question, setQuestion] = useState('');
    const { messages, loading, error, askQuestion, clearMessages } = useQA();
    const { transcript, isListening, startListening, stopListening, resetTranscript, isSupported: voiceSupported } = useVoiceRecognition();
    const messagesEndRef = useRef<HTMLDivElement>(null);

    const suggestedQuestions = [
        "How many renewals expire in the next 30 days?",
        "What is the status of policy P001?",
        "Show me policies for Acme Corporation",
        "Which policies have the highest priority?",
        "List all active policies expiring in 60 days",
    ];

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    // Update question field with voice transcript
    useEffect(() => {
        if (transcript) {
            setQuestion(transcript);
        }
    }, [transcript]);

    // Auto-submit when voice recognition ends
    useEffect(() => {
        if (!isListening && transcript && transcript.trim()) {
            // Wait a moment to ensure transcript is complete
            const timer = setTimeout(() => {
                handleSubmit(new Event('submit') as any);
                resetTranscript();
            }, 500);
            return () => clearTimeout(timer);
        }
    }, [isListening, transcript]);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (question.trim() && !loading) {
            askQuestion(question);
            setQuestion('');
        }
    };

    const handleSuggestedQuestion = (q: string) => {
        setQuestion(q);
    };

    const toggleVoiceInput = () => {
        if (isListening) {
            stopListening();
        } else {
            startListening();
        }
    };

    return (
        <div className="qa-container">
            <div className="qa-header">
                <div>
                    <h2 className="page-title">QA Assistant</h2>
                    <p className="page-subtitle">Ask questions about your renewal pipeline</p>
                </div>
                <button className="clear-btn" onClick={clearMessages}>
                    🗑️ Clear Chat
                </button>
            </div>

            <div className="qa-body">
                <div className="messages-container">
                    {messages.length === 0 && (
                        <div className="welcome-message">
                            <h3>👋 Welcome to the QA Assistant!</h3>
                            <p>Ask me anything about your renewal pipeline, policies, or clients.</p>
                            <p className="help-text">
                                I can answer questions using live data from CRM, Email, Calendar, and other systems.
                            </p>
                            {voiceSupported && (
                                <p className="help-text">
                                    🎤 Voice input available - click the microphone button to speak your question!
                                </p>
                            )}
                        </div>
                    )}

                    {messages.map((message) => (
                        <MessageBubble
                            key={message.id}
                            type={message.type}
                            content={message.content}
                            timestamp={message.timestamp}
                            confidence={message.confidence}
                            sources={message.sources}
                        />
                    ))}

                    {loading && (
                        <div className="typing-indicator">
                            <span></span>
                            <span></span>
                            <span></span>
                        </div>
                    )}

                    {error && (
                        <div className="error-message-qa">
                            <strong>Error:</strong> {error}
                        </div>
                    )}

                    <div ref={messagesEndRef} />
                </div>

                {messages.length === 0 && (
                    <div className="suggested-questions">
                        <h4>Suggested Questions:</h4>
                        <div className="suggestions-grid">
                            {suggestedQuestions.map((q, idx) => (
                                <button
                                    key={idx}
                                    className="suggestion-btn"
                                    onClick={() => handleSuggestedQuestion(q)}
                                >
                                    {q}
                                </button>
                            ))}
                        </div>
                    </div>
                )}
            </div>

            <form className="qa-input-form" onSubmit={handleSubmit}>
                {voiceSupported && (
                    <button
                        type="button"
                        className={`voice-btn ${isListening ? 'listening' : ''}`}
                        onClick={toggleVoiceInput}
                        disabled={loading}
                        title={isListening ? "Stop listening" : "Start voice input"}
                    >
                        {isListening ? '🔴' : '🎤'}
                    </button>
                )}
                <input
                    type="text"
                    className="qa-input"
                    placeholder={isListening ? "Listening..." : "Ask a question about your renewals..."}
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    disabled={loading || isListening}
                />
                <button
                    type="submit"
                    className="qa-submit-btn"
                    disabled={loading || !question.trim()}
                >
                    {loading ? '⏳' : '📤'} Send
                </button>
            </form>
        </div>
    );
};
