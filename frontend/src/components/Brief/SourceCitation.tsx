import React from 'react';
import './Brief.css';

interface SourceCitationProps {
    system: string;
    type: string;
    recordId?: string;
}

export const SourceCitation: React.FC<SourceCitationProps> = ({ system, type, recordId }) => {
    const getSystemColor = (sys: string) => {
        const colors: { [key: string]: string } = {
            'CRM': '#3b82f6',
            'Email': '#10b981',
            'Calendar': '#f59e0b',
            'Teams': '#8b5cf6',
            'BrokerApp': '#ec4899',
        };
        return colors[sys] || '#6b7280';
    };

    const color = getSystemColor(system);

    return (
        <span className="source-citation" style={{ backgroundColor: `${color}15`, borderColor: color }}>
            <span className="source-icon" style={{ color }}>📎</span>
            <span className="source-text" style={{ color }}>
                {system} - {type}
                {recordId && ` (${recordId})`}
            </span>
        </span>
    );
};
