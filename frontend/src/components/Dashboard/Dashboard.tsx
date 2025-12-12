import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../../services/api';
import { AnalyticsSummary } from '../../services/types';
import { MetricsCard } from './MetricsCard';
import { Loading } from '../Common/Loading';
import { formatCurrency } from '../../utils/formatters';
import './Dashboard.css';

export const Dashboard: React.FC = () => {
    const navigate = useNavigate();
    const [loading, setLoading] = useState(true);
    const [metrics, setMetrics] = useState<AnalyticsSummary | null>(null);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        loadMetrics();
    }, []);

    const loadMetrics = async () => {
        try {
            setLoading(true);
            const response = await api.getAnalyticsSummary();
            setMetrics(response.metrics);
        } catch (err: any) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    if (loading) return <Loading message="Loading dashboard..." />;
    if (error) return <div className="error-message">Error: {error}</div>;
    if (!metrics) return <div className="error-message">No data available</div>;

    return (
        <div className="dashboard-container">
            <div className="dashboard-header">
                <h2 className="page-title">Dashboard Overview</h2>
                <p className="page-subtitle">Real-time renewal pipeline insights</p>
            </div>

            <div className="metrics-grid">
                <MetricsCard
                    title="Total Renewals"
                    value={metrics.total_renewals}
                    subtitle="Policies in pipeline"
                    icon="📋"
                    color="#3b82f6"
                />

                <MetricsCard
                    title="High Priority"
                    value={metrics.high_priority_count}
                    subtitle="Requires immediate attention"
                    icon="🔴"
                    color="#ef4444"
                />

                <MetricsCard
                    title="Premium at Risk"
                    value={formatCurrency(metrics.total_premium_at_risk)}
                    subtitle="Total value in pipeline"
                    icon="💰"
                    color="#10b981"
                />

                <MetricsCard
                    title="Next 30 Days"
                    value={metrics.next_30_days}
                    subtitle="Expiring soon"
                    icon="⏰"
                    color="#f59e0b"
                />
            </div>

            <div className="dashboard-sections">
                <div className="dashboard-card">
                    <h3 className="card-title">Expiry Timeline</h3>
                    <div className="timeline-chart">
                        <div className="timeline-item">
                            <div className="timeline-bar" style={{
                                width: `${(metrics.next_30_days / metrics.total_renewals) * 100}%`,
                                backgroundColor: '#ef4444'
                            }}></div>
                            <div className="timeline-label">
                                <span>0-30 days</span>
                                <strong>{metrics.next_30_days}</strong>
                            </div>
                        </div>

                        <div className="timeline-item">
                            <div className="timeline-bar" style={{
                                width: `${(metrics.next_60_days / metrics.total_renewals) * 100}%`,
                                backgroundColor: '#f59e0b'
                            }}></div>
                            <div className="timeline-label">
                                <span>31-60 days</span>
                                <strong>{metrics.next_60_days}</strong>
                            </div>
                        </div>

                        <div className="timeline-item">
                            <div className="timeline-bar" style={{
                                width: `${(metrics.next_90_days / metrics.total_renewals) * 100}%`,
                                backgroundColor: '#3b82f6'
                            }}></div>
                            <div className="timeline-label">
                                <span>61-90 days</span>
                                <strong>{metrics.next_90_days}</strong>
                            </div>
                        </div>
                    </div>
                </div>

                <div className="dashboard-card">
                    <h3 className="card-title">Quick Actions</h3>
                    <div className="quick-actions">
                        <button
                            className="action-button primary"
                            onClick={() => navigate('/pipeline')}
                        >
                            📋 View Full Pipeline
                        </button>
                        <button
                            className="action-button secondary"
                            onClick={() => navigate('/qa')}
                        >
                            💬 Ask QA Assistant
                        </button>
                        <button
                            className="action-button secondary"
                            onClick={loadMetrics}
                        >
                            🔄 Refresh Data
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
};
