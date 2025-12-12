import React from 'react';
import './Dashboard.css';

interface MetricsCardProps {
    title: string;
    value: string | number;
    subtitle?: string;
    icon: string;
    color?: string;
    trend?: {
        value: number;
        label: string;
    };
}

export const MetricsCard: React.FC<MetricsCardProps> = ({
    title,
    value,
    subtitle,
    icon,
    color = '#3b82f6',
    trend,
}) => {
    return (
        <div className="metrics-card" style={{ borderLeftColor: color }}>
            <div className="metrics-header">
                <div className="metrics-icon" style={{ backgroundColor: `${color}15` }}>
                    <span style={{ color }}>{icon}</span>
                </div>
                <h3 className="metrics-title">{title}</h3>
            </div>

            <div className="metrics-value">{value}</div>

            {subtitle && <p className="metrics-subtitle">{subtitle}</p>}

            {trend && (
                <div className="metrics-trend">
                    <span className={`trend-indicator ${trend.value >= 0 ? 'positive' : 'negative'}`}>
                        {trend.value >= 0 ? '↑' : '↓'} {Math.abs(trend.value)}%
                    </span>
                    <span className="trend-label">{trend.label}</span>
                </div>
            )}
        </div>
    );
};
