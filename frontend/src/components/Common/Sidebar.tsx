import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import './Common.css';

export const Sidebar: React.FC = () => {
    const navigate = useNavigate();
    const location = useLocation();

    const menuItems = [
        { path: '/', label: 'Dashboard', icon: '📊' },
        { path: '/pipeline', label: 'Pipeline', icon: '📋' },
        { path: '/qa', label: 'QA Assistant', icon: '💬' },
    ];

    return (
        <aside className="sidebar">
            <nav className="sidebar-nav">
                {menuItems.map((item) => (
                    <button
                        key={item.path}
                        className={`sidebar-item ${location.pathname === item.path ? 'active' : ''}`}
                        onClick={() => navigate(item.path)}
                    >
                        <span className="sidebar-icon">{item.icon}</span>
                        <span className="sidebar-label">{item.label}</span>
                    </button>
                ))}
            </nav>

            <div className="sidebar-footer">
                <div className="connector-status">
                    <h4>Connected Systems</h4>
                    <div className="connector-list">
                        <div className="connector-item">
                            <span className="connector-dot"></span>
                            <span>CRM</span>
                        </div>
                        <div className="connector-item">
                            <span className="connector-dot"></span>
                            <span>Email</span>
                        </div>
                        <div className="connector-item">
                            <span className="connector-dot"></span>
                            <span>Calendar</span>
                        </div>
                        <div className="connector-item">
                            <span className="connector-dot"></span>
                            <span>Teams</span>
                        </div>
                        <div className="connector-item">
                            <span className="connector-dot"></span>
                            <span>Broker App</span>
                        </div>
                    </div>
                </div>
            </div>
        </aside>
    );
};
