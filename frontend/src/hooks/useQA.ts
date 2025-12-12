import { useState } from 'react';
import { api } from '../services/api';
import { QAResponse } from '../services/types';

interface Message {
    id: string;
    type: 'user' | 'assistant';
    content: string;
    timestamp: string;
    confidence?: number;
    sources?: any[];
}

export const useQA = () => {
    const [loading, setLoading] = useState<boolean>(false);
    const [error, setError] = useState<string | null>(null);
    const [messages, setMessages] = useState<Message[]>([]);

    const askQuestion = async (question: string) => {
        if (!question.trim()) return;

        // Add user message
        const userMessage: Message = {
            id: `user-${Date.now()}`,
            type: 'user',
            content: question,
            timestamp: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, userMessage]);

        setLoading(true);
        setError(null);

        try {
            const response = await api.askQuestion(question);
            const qaData: QAResponse = response.data;

            // Add assistant message
            const assistantMessage: Message = {
                id: `assistant-${Date.now()}`,
                type: 'assistant',
                content: qaData.answer,
                timestamp: qaData.timestamp,
                confidence: qaData.confidence,
                sources: qaData.sources,
            };
            setMessages((prev) => [...prev, assistantMessage]);
        } catch (err: any) {
            setError(err.message || 'Failed to get answer');
            console.error('QA error:', err);

            // Add error message
            const errorMessage: Message = {
                id: `error-${Date.now()}`,
                type: 'assistant',
                content: 'Sorry, I encountered an error while processing your question. Please try again.',
                timestamp: new Date().toISOString(),
            };
            setMessages((prev) => [...prev, errorMessage]);
        } finally {
            setLoading(false);
        }
    };

    const clearMessages = () => {
        setMessages([]);
        setError(null);
    };

    return {
        messages,
        loading,
        error,
        askQuestion,
        clearMessages,
    };
};
