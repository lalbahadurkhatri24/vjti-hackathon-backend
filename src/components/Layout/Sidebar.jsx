import React from 'react';
import { NavLink } from 'react-router-dom';
import { Home, LayoutDashboard, Settings, HelpCircle, Moon, Sun } from 'lucide-react';
import './Layout.css';

const Sidebar = ({ darkMode, toggleDarkMode }) => {
    return (
        <aside className={`sidebar glass-panel ${darkMode ? 'dark' : ''}`}>
            <div className="sidebar-header">
                <div className="logo-icon"></div>
                <h2>MAGICLEADS</h2>
            </div>

            <nav className="sidebar-nav">
                <NavLink to="/" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`} end>
                    <Home size={20} />
                    <span>Upload</span>
                </NavLink>
                <NavLink to="/dashboard" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
                    <LayoutDashboard size={20} />
                    <span>Dashboard</span>
                </NavLink>
            </nav>

            <div className="sidebar-footer">
                <button className="nav-item" onClick={toggleDarkMode}>
                    {darkMode ? <Sun size={20} /> : <Moon size={20} />}
                    <span>{darkMode ? 'Light Mode' : 'Dark Mode'}</span>
                </button>
                <button className="nav-item">
                    <Settings size={20} />
                    <span>Settings</span>
                </button>
                <button className="nav-item">
                    <HelpCircle size={20} />
                    <span>Help</span>
                </button>
            </div>
        </aside>
    );
};

export default Sidebar;
