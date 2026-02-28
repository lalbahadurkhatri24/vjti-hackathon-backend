import React, { useState } from 'react';
import { FileText } from 'lucide-react';
import './ManualInputCard.css';

const ManualInputCard = ({ onProcessText }) => {
    const [text, setText] = useState('');
    const [isProcessing, setIsProcessing] = useState(false);

    const handleSubmit = (e) => {
        e.preventDefault();
        if (text.trim()) {
            setIsProcessing(true);
            if (onProcessText) {
                onProcessText(text);
            }
            // Simple timeout for demonstration if parent doesn't reset state
            setTimeout(() => setIsProcessing(false), 2000);
        }
    };

    return (
        <div className="manual-card-container">
            <div className="manual-card-header">
                <h2 className="manual-card-title">
                    <FileText className="manual-card-title-icon" size={20} />
                    Manual Input
                </h2>
                <p className="manual-card-subtitle">Paste email content directly below</p>
            </div>

            <textarea
                className="manual-textarea"
                placeholder="Paste your outreach plan, notes, or event details to define your mission."
                value={text}
                onChange={(e) => setText(e.target.value)}
            />

            <button
                className={`extract-btn ${isProcessing ? 'processing' : ''}`}
                onClick={handleSubmit}
                disabled={!text.trim() || isProcessing}
            >
                {isProcessing ? 'Extracting...' : 'Extract Data'}
            </button>
        </div>
    );
};

export default ManualInputCard;
