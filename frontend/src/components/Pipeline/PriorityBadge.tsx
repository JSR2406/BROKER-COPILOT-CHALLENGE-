import React from 'react';
import { getPriorityColor, getPriorityLabel } from '../../utils/formatters';
import './Pipeline.css';

interface PriorityBadgeProps {
    score: number;
    showLabel?: boolean;
}

export const PriorityBadge: React.FC<PriorityBadgeProps> = ({ score, showLabel = true }) => {
    const color = getPriorityColor(score);
    const label = getPriorityLabel(score);

    return (
        <div className="priority-badge" style={{ backgroundColor: `${color}15`, borderColor: color }}>
            <div className="priority-dot" style={{ backgroundColor: color }}></div>
            <span className="priority-score" style={{ color }}>{Math.round(score)}</span>
            {showLabel && <span className="priority-label" style={{ color }}>{label}</span>}
        </div>
    );
};
