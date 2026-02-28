import React, { useState, useEffect } from 'react';
import { generateMockAnalysis, getSummaryStats } from '../utils/mockData';
import { Mail, AlertCircle, Clock, CheckCircle, Bell, Calendar } from 'lucide-react';
import './Dashboard.css';

const StatusBadge = ({ status }) => {
    const statusConfig = {
        urgent: { color: 'red', icon: <AlertCircle size={14} />, label: 'Urgent' },
        pending: { color: 'yellow', icon: <Clock size={14} />, label: 'Pending' },
        completed: { color: 'green', icon: <CheckCircle size={14} />, label: 'Completed' },
        unread: { color: 'blue', icon: <Bell size={14} />, label: 'Unread' }
    };

    const config = statusConfig[status] || statusConfig.unread;

    return (
        <span className={`status-badge ${config.color}`}>
            {config.icon}
            {config.label}
        </span>
    );
};

const Dashboard = () => {
    const [data, setData] = useState([]);
    const [stats, setStats] = useState({});

    useEffect(() => {
        // In a real app we would fetch the extracted data from context/state
        const extractedData = generateMockAnalysis();
        setData(extractedData);
        setStats(getSummaryStats(extractedData));
    }, []);

    return (
        <div className="dashboard-container fade-in">
            <header className="page-header">
                <h1>Analysis Overview</h1>
                <p>Insights extracted from your recent uploads.</p>
            </header>

            {/* Summary Stats */}
            <div className="stats-grid">
                <div className="stat-card glass-panel">
                    <div className="stat-icon blue"><Mail size={24} /></div>
                    <div className="stat-info">
                        <h3>Total Items</h3>
                        <p className="stat-value">{stats.total || 0}</p>
                    </div>
                </div>
                <div className="stat-card glass-panel">
                    <div className="stat-icon red"><AlertCircle size={24} /></div>
                    <div className="stat-info">
                        <h3>Action Required</h3>
                        <p className="stat-value">{stats.urgent || 0}</p>
                    </div>
                </div>
                <div className="stat-card glass-panel">
                    <div className="stat-icon yellow"><Clock size={24} /></div>
                    <div className="stat-info">
                        <h3>Pending</h3>
                        <p className="stat-value">{stats.pending || 0}</p>
                    </div>
                </div>
                <div className="stat-card glass-panel">
                    <div className="stat-icon green"><CheckCircle size={24} /></div>
                    <div className="stat-info">
                        <h3>Completed</h3>
                        <p className="stat-value">{stats.completed || 0}</p>
                    </div>
                </div>
            </div>

            <div className="dashboard-layout">
                {/* Main List */}
                <div className="main-feed">
                    <h2 className="section-title">Processed Intelligence</h2>
                    <div className="cards-list">
                        {data.map(item => (
                            <div key={item.id} className="mail-card glass-panel">
                                <div className="card-header">
                                    <div className="sender-info">
                                        <div className="sender-avatar">{item.sender.charAt(0).toUpperCase()}</div>
                                        <div>
                                            <h4>{item.sender}</h4>
                                            <span className="date">{item.date}</span>
                                        </div>
                                    </div>
                                    <StatusBadge status={item.status} />
                                </div>
                                <div className="card-body">
                                    <h3 className="subject">{item.subject}</h3>
                                    <p className="summary-text">{item.summary}</p>
                                </div>
                                <div className="card-footer">
                                    <span className="category-tag">{item.category}</span>
                                    {item.deadline && (
                                        <span className="deadline-tag">
                                            <Calendar size={14} />
                                            Due: {item.deadline}
                                        </span>
                                    )}
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Sidebar Insights */}
                <div className="insights-sidebar">
                    <div className="insight-panel glass-panel">
                        <h3 className="panel-title"><Bell size={18} /> Important Updates</h3>
                        <ul className="updates-list">
                            {data.filter(d => d.status === 'urgent' || d.status === 'unread').map(d => (
                                <li key={`update-${d.id}`} className="update-item">
                                    <div className={`update-dot ${d.status === 'urgent' ? 'red' : 'blue'}`}></div>
                                    <div className="update-content">
                                        <strong>{d.subject}</strong>
                                        <span>{d.sender}</span>
                                    </div>
                                </li>
                            ))}
                        </ul>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Dashboard;
