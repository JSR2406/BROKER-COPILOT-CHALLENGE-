import { useState, useEffect } from 'react';
import { api } from '../services/api';
import { PolicyRecord } from '../services/types';

export const usePipeline = (days: number = 90, autoLoad: boolean = true) => {
    const [loading, setLoading] = useState<boolean>(false);
    const [error, setError] = useState<string | null>(null);
    const [pipeline, setPipeline] = useState<PolicyRecord[]>([]);
    const [count, setCount] = useState<number>(0);

    const loadPipeline = async (filterDays?: number, filterStatus?: string) => {
        setLoading(true);
        setError(null);

        try {
            const response = await api.getPipeline(filterDays || days, filterStatus);
            setPipeline(response.renewals);
            setCount(response.count);
        } catch (err: any) {
            setError(err.message || 'Failed to load pipeline');
            console.error('Pipeline load error:', err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        if (autoLoad) {
            loadPipeline();
        }
    }, [autoLoad, days]);

    return {
        pipeline,
        count,
        loading,
        error,
        loadPipeline,
        reload: () => loadPipeline(),
    };
};
