import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { api } from '../../services/api';
import { Brief } from '../../services/types';
import { SourceCitation } from './SourceCitation';
import { Loading } from '../Common/Loading';
import { formatCurrency, formatDate, formatDateTime } from '../../utils/formatters';
import './Brief.css';

export const BriefViewer: React.FC = () => {
    const { policyId } = useParams<{ policyId: string }>();
    const navigate = useNavigate();
    const [loading, setLoading] = useState(true);
    const [brief, setBrief] = useState<Brief | null>(null);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        if (policyId) {
            generateBrief(policyId);
        }
    }, [policyId]);

    const generateBrief = async (id: string) => {
        try {
            setLoading(true);
            setError(null);
            const response = await api.generateBrief(id);
            setBrief(response.brief);
        } catch (err: any) {
            setError(err.message || 'Failed to generate brief');
        } finally {
            setLoading(false);
        }
    };

    if (loading) return <Loading message="Generating renewal brief..." />;
    if (error) return (
        <div className="error-container">
            <h3>Error Generating Brief</h3>
            <p>{error}</p>
            <button onClick={() => navigate('/pipeline')}>Back to Pipeline</button>
        </div>
    );
    if (!brief) return <div>No brief data available</div>;

    return (
        <div className="brief-container">
            <div className="brief-header">
                <div>
                    <h2 className="brief-title">Renewal Brief: {brief.client_name}</h2>
                    <p className="brief-subtitle">Policy {brief.policy_id}</p>
                </div>
                <div className="brief-actions">
                    <button className="btn-secondary" onClick={() => navigate('/pipeline')}>
                        ← Back to Pipeline
                    </button>
                    <button className="btn-primary" onClick={() => window.print()}>
                        📄 Export PDF
                    </button>
                </div>
            </div>

            <div className="brief-content">
                {/* Policy Details Section */}
                <section className="brief-section">
                    <h3 className="section-title">Policy Details</h3>
                    <div className="details-grid">
                        <div className="detail-item">
                            <label>Carrier</label>
                            <strong>{brief.policy_details.carrier}</strong>
                        </div>
                        <div className="detail-item">
                            <label>Policy Type</label>
                            <strong>{brief.policy_details.policy_type}</strong>
                        </div>
                        <div className="detail-item">
                            <label>Premium</label>
                            <strong className="premium-value">
                                {formatCurrency(brief.policy_details.premium)}
                            </strong>
                        </div>
                        <div className="detail-item">
                            <label>Expiry Date</label>
                            <strong>{formatDate(brief.policy_details.expiry_date)}</strong>
                        </div>
                        <div className="detail-item">
                            <label>Status</label>
                            <span className={`status-badge status-${brief.policy_details.status.toLowerCase()}`}>
                                {brief.policy_details.status}
                            </span>
                        </div>
                    </div>
                </section>

                {/* Recent Communications */}
                <section className="brief-section">
                    <h3 className="section-title">Recent Communications</h3>
                    {brief.recent_communications.length > 0 ? (
                        <div className="communications-list">
                            {brief.recent_communications.map((comm, idx) => (
                                <div key={idx} className="communication-item">
                                    <div className="comm-header">
                                        <strong>{comm.subject}</strong>
                                        <span className="comm-date">{formatDate(comm.date)}</span>
                                    </div>
                                    <p className="comm-snippet">{comm.snippet}</p>
                                    <SourceCitation system={comm.source} type="Email" />
                                </div>
                            ))}
                        </div>
                    ) : (
                        <p className="empty-message">No recent communications found</p>
                    )}
                </section>

                {/* Upcoming Meetings */}
                <section className="brief-section">
                    <h3 className="section-title">Upcoming Meetings</h3>
                    {brief.upcoming_meetings.length > 0 ? (
                        <div className="meetings-list">
                            {brief.upcoming_meetings.map((meeting, idx) => (
                                <div key={idx} className="meeting-item">
                                    <div className="meeting-header">
                                        <strong>{meeting.title}</strong>
                                        <span className="meeting-date">{formatDateTime(meeting.date)}</span>
                                    </div>
                                    <p className="meeting-attendees">
                                        Attendees: {meeting.attendees.join(', ')}
                                    </p>
                                    <SourceCitation system={meeting.source} type="Calendar Event" />
                                </div>
                            ))}
                        </div>
                    ) : (
                        <p className="empty-message">No upcoming meetings scheduled</p>
                    )}
                </section>

                {/* Recommended Actions */}
                <section className="brief-section">
                    <h3 className="section-title">Recommended Actions</h3>
                    <ul className="actions-list">
                        {brief.recommended_actions.map((action, idx) => (
                            <li key={idx} className="action-item">
                                <span className="action-bullet">✓</span>
                                {action}
                            </li>
                        ))}
                    </ul>
                </section>

                {/* Source Citations */}
                <section className="brief-section">
                    <h3 className="section-title">Data Sources</h3>
                    <div className="sources-grid">
                        {brief.sources.map((source, idx) => (
                            <SourceCitation
                                key={idx}
                                system={source.system}
                                type={source.type}
                                recordId={source.record_id}
                            />
                        ))}
                    </div>
                </section>

                {/* Footer */}
                <div className="brief-footer">
                    <p>Generated: {formatDateTime(brief.generated_at)}</p>
                    <p className="traceability-note">
                        🔒 All data sourced from live systems - 100% traceable
                    </p>
                </div>
            </div>
        </div>
    );
};
