import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { MainLayout } from './components/Layout/MainLayout';
import { Dashboard } from './components/Dashboard/Dashboard';
import { PipelinePage } from './pages/PipelinePage';
import { BriefViewer } from './components/Brief/BriefViewer';
import { QAChat } from './components/QA/QAChat';
import './App.css';

const App: React.FC = () => {
    return (
        <Router>
            <MainLayout>
                <Routes>
                    <Route path="/" element={<Dashboard />} />
                    <Route path="/pipeline" element={<PipelinePage />} />
                    <Route path="/brief/:policyId" element={<BriefViewer />} />
                    <Route path="/qa" element={<QAChat />} />
                    <Route path="*" element={<NotFound />} />
                </Routes>
            </MainLayout>
        </Router>
    );
};

const NotFound: React.FC = () => {
    return (
        <div style={{
            textAlign: 'center',
            padding: '4rem 2rem',
            background: 'white',
            borderRadius: '12px',
            boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)'
        }}>
            <h2 style={{ fontSize: '2rem', marginBottom: '1rem', color: '#111827' }}>
                404 - Page Not Found
            </h2>
            <p style={{ color: '#6b7280', marginBottom: '2rem' }}>
                The page you're looking for doesn't exist.
            </p>
            <a
                href="/"
                style={{
                    display: 'inline-block',
                    padding: '0.75rem 1.5rem',
                    background: '#3b82f6',
                    color: 'white',
                    textDecoration: 'none',
                    borderRadius: '8px',
                    fontWeight: '500'
                }}
            >
                Go to Dashboard
            </a>
        </div>
    );
};

export default App;
