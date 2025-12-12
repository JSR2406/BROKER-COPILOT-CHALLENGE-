import React from 'react';
import { Header } from '../Common/Header';
import { Sidebar } from '../Common/Sidebar';
import './Layout.css';

interface MainLayoutProps {
    children: React.ReactNode;
}

export const MainLayout: React.FC<MainLayoutProps> = ({ children }) => {
    return (
        <div className="app-container">
            <Header />
            <div className="app-body">
                <Sidebar />
                <main className="main-content">
                    {children}
                </main>
            </div>
        </div>
    );
};
