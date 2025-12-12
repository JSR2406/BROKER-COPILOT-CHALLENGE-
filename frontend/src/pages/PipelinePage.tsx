import React, { useState } from 'react';
import { usePipeline } from '../hooks/usePipeline';
import { PipelineTable } from '../components/Pipeline/PipelineTable';
import { Loading } from '../components/Common/Loading';

export const PipelinePage: React.FC = () => {
    const [daysFilter, setDaysFilter] = useState(90);
    const [statusFilter, setStatusFilter] = useState<string>('');
    const { pipeline, count, loading, error, loadPipeline } = usePipeline(daysFilter, true);

    const handleFilterChange = (days: number, status?: string) => {
        setDaysFilter(days);
        setStatusFilter(status || '');
        loadPipeline(days, status);
    };

    if (loading) return <Loading message="Loading pipeline..." />;

    return (
        <div className="pipeline-page">
            <div className="page-header">
                <div>
                    <h2 className="page-title">Renewal Pipeline</h2>
                    <p className="page-subtitle">
                        {count} {count === 1 ? 'renewal' : 'renewals'} in pipeline
                    </p>
                </div>
            </div>

            <div className="filters-bar">
                <div className="filter-group">
                    <label>Expiry Window:</label>
                    <div className="filter-buttons">
                        <button
                            className={`filter-btn ${daysFilter === 30 ? 'active' : ''}`}
                            onClick={() => handleFilterChange(30, statusFilter)}
                        >
                            30 Days
                        </button>
                        <button
                            className={`filter-btn ${daysFilter === 60 ? 'active' : ''}`}
                            onClick={() => handleFilterChange(60, statusFilter)}
                        >
                            60 Days
                        </button>
                        <button
                            className={`filter-btn ${daysFilter === 90 ? 'active' : ''}`}
                            onClick={() => handleFilterChange(90, statusFilter)}
                        >
                            90 Days
                        </button>
                        <button
                            className={`filter-btn ${daysFilter === 180 ? 'active' : ''}`}
                            onClick={() => handleFilterChange(180, statusFilter)}
                        >
                            180 Days
                        </button>
                    </div>
                </div>

                <div className="filter-group">
                    <label>Status:</label>
                    <select
                        className="filter-select"
                        value={statusFilter}
                        onChange={(e) => handleFilterChange(daysFilter, e.target.value)}
                    >
                        <option value="">All Statuses</option>
                        <option value="Active">Active</option>
                        <option value="Pending">Pending</option>
                        <option value="Expired">Expired</option>
                        <option value="Cancelled">Cancelled</option>
                    </select>
                </div>
            </div>

            {error && (
                <div className="error-banner">
                    <strong>Error:</strong> {error}
                </div>
            )}

            <PipelineTable renewals={pipeline} />
        </div>
    );
};
