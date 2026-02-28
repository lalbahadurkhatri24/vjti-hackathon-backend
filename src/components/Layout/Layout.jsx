import React, { useState, useEffect } from 'react';
import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';
import './Layout.css';

const Layout = () => {
    const [darkMode, setDarkMode] = useState(false);

    useEffect(() => {
        if (darkMode) {
            document.body.classList.add('dark-mode');
        } else {
            document.body.classList.remove('dark-mode');
        }
    }, [darkMode]);

    const toggleDarkMode = () => setDarkMode(!darkMode);

    return (
        <div className="app-layout">
            <Sidebar darkMode={darkMode} toggleDarkMode={toggleDarkMode} />
            <main className="main-content">
                <header className="topbar">
                    <div className="user-profile">
                        <div className="avatar">U</div>
                        <span>User Account</span>
                    </div>
                </header>
                <div className="page-container">
                    <Outlet />
                </div>
            </main>
        </div>
    );
};

export default Layout;
