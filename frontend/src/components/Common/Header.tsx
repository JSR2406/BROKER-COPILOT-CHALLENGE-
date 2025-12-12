import React from 'react';
import './Common.css';

export const Header: React.FC = () => {
    return (
        <header className="header">
            <div className="header-content">
                <div className="header-left">
                    <h1 className="header-title">🤖 Broker Copilot</h1>
                    <span className="header-subtitle">Renewal Orchestration Assistant</span>
                </div>
                <div className="header-right">
                    <div className="status-indicator">
                        <span className="status-dot active"></span>
                        <span className="status-text">All Systems Operational</span>
                    </div>
                </div>
            </div>
        </header>
    );
};
