import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { PolicyRecord } from '../../services/types';
import { PriorityBadge } from './PriorityBadge';
import { formatCurrency, formatDate, getDaysUntilExpiry } from '../../utils/formatters';
import './Pipeline.css';

interface PipelineTableProps {
    renewals: PolicyRecord[];
}

export const PipelineTable: React.FC<PipelineTableProps> = ({ renewals }) => {
    const navigate = useNavigate();
    const [sortField, setSortField] = useState<keyof PolicyRecord>('priority_score');
    const [sortDirection, setSortDirection] = useState<'asc' | 'desc'>('desc');

    const handleSort = (field: keyof PolicyRecord) => {
        if (sortField === field) {
            setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
        } else {
            setSortField(field);
            setSortDirection('desc');
        }
    };

    const sortedRenewals = [...renewals].sort((a, b) => {
        const aVal = a[sortField];
        const bVal = b[sortField];

        if (aVal === undefined || bVal === undefined) return 0;

        const comparison = aVal < bVal ? -1 : aVal > bVal ? 1 : 0;
        return sortDirection === 'asc' ? comparison : -comparison;
    });

    const handleGenerateBrief = (policyId: string) => {
        navigate(`/brief/${policyId}`);
    };

    return (
        <div className="pipeline-table-container">
            <table className="pipeline-table">
                <thead>
                    <tr>
                        <th onClick={() => handleSort('priority_score')} className="sortable">
                            Priority {sortField === 'priority_score' && (sortDirection === 'asc' ? '↑' : '↓')}
                        </th>
                        <th onClick={() => handleSort('client_name')} className="sortable">
                            Client {sortField === 'client_name' && (sortDirection === 'asc' ? '↑' : '↓')}
                        </th>
                        <th onClick={() => handleSort('policy_type')} className="sortable">
                            Type {sortField === 'policy_type' && (sortDirection === 'asc' ? '↑' : '↓')}
                        </th>
                        <th onClick={() => handleSort('premium')} className="sortable">
                            Premium {sortField === 'premium' && (sortDirection === 'asc' ? '↑' : '↓')}
                        </th>
                        <th onClick={() => handleSort('expiry_date')} className="sortable">
                            Expiry {sortField === 'expiry_date' && (sortDirection === 'asc' ? '↑' : '↓')}
                        </th>
                        <th>Days Left</th>
                        <th onClick={() => handleSort('status')} className="sortable">
                            Status {sortField === 'status' && (sortDirection === 'asc' ? '↑' : '↓')}
                        </th>
                        <th>Source</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {sortedRenewals.map((renewal) => {
                        const daysLeft = getDaysUntilExpiry(renewal.expiry_date);
                        const isUrgent = daysLeft <= 30;

                        return (
                            <tr key={renewal.policy_id}>
                                <td>
                                    <PriorityBadge score={renewal.priority_score || 0} />
                                </td>
                                <td>
                                    <div className="client-cell">
                                        <strong>{renewal.client_name}</strong>
                                        <span className="policy-id">{renewal.policy_id}</span>
                                    </div>
                                </td>
                                <td>{renewal.policy_type}</td>
                                <td className="premium-cell">{formatCurrency(renewal.premium)}</td>
                                <td>{formatDate(renewal.expiry_date)}</td>
                                <td>
                                    <span className={`days-left ${isUrgent ? 'urgent' : ''}`}>
                                        {daysLeft} days
                                    </span>
                                </td>
                                <td>
                                    <span className={`status-badge status-${renewal.status.toLowerCase()}`}>
                                        {renewal.status}
                                    </span>
                                </td>
                                <td>
                                    <a
                                        href="#"
                                        className="source-link"
                                        title={`${renewal.source}: ${renewal.policy_id}`}
                                        onClick={(e) => e.preventDefault()}
                                    >
                                        🔗 {renewal.source}
                                    </a>
                                </td>
                                <td>
                                    <button
                                        className="action-btn"
                                        onClick={() => handleGenerateBrief(renewal.policy_id)}
                                    >
                                        Generate Brief
                                    </button>
                                </td>
                            </tr>
                        );
                    })}
                </tbody>
            </table>

            {sortedRenewals.length === 0 && (
                <div className="empty-state">
                    <p>No renewals found matching your criteria.</p>
                </div>
            )}
        </div>
    );
};
