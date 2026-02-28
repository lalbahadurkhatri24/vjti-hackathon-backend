import React, { useState } from 'react';
import './Home.css';
import { UploadCloud, FileText, FileImage, Image as ImageIcon } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

const Home = () => {
    const [dragActive, setDragActive] = useState(false);
    const [textInput, setTextInput] = useState('');
    const [isProcessing, setIsProcessing] = useState(false);
    const navigate = useNavigate();

    const handleDrag = (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === 'dragenter' || e.type === 'dragover') {
            setDragActive(true);
        } else if (e.type === 'dragleave') {
            setDragActive(false);
        }
    };

    const handleDrop = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);

        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            startProcessing();
        }
    };

    const handleChange = (e) => {
        e.preventDefault();
        if (e.target.files && e.target.files[0]) {
            startProcessing();
        }
    };

    const handleTextSubmit = (e) => {
        e.preventDefault();
        if (textInput.trim()) {
            startProcessing();
        }
    };

    const startProcessing = () => {
        setIsProcessing(true);

        // Simulate OCR and AI Analysis delay
        setTimeout(() => {
            setIsProcessing(false);
            navigate('/dashboard');
        }, 2500);
    };

    return (
        <div className="home-container fade-in">
            <header className="page-header">
                <h1>Input Source</h1>
                <p>Upload a document, image, or paste text to extract email insights.</p>
            </header>

            <div className="input-split-layout">
                {/* Upload Section */}
                <section className="upload-section glass-panel">
                    <h2><UploadCloud className="icon" /> File Upload</h2>
                    <p className="subtitle">Supported formats: PDF, JPG, PNG, TXT</p>

                    <form
                        className={`drop-zone ${dragActive ? 'drag-active' : ''}`}
                        onDragEnter={handleDrag}
                        onDragLeave={handleDrag}
                        onDragOver={handleDrag}
                        onDrop={handleDrop}
                    >
                        <input
                            type="file"
                            id="file-upload"
                            multiple={false}
                            onChange={handleChange}
                            accept=".pdf,.jpg,.jpeg,.png,.txt"
                        />
                        <label htmlFor="file-upload" className="drop-zone-content">
                            <div className="upload-icons">
                                <FileText size={48} className="dimmed-icon" />
                                <UploadCloud size={64} className="main-icon" />
                                <ImageIcon size={48} className="dimmed-icon" />
                            </div>
                            <h3>Drag & Drop or click to browse</h3>
                            <p>Maximum file size: 10MB</p>
                        </label>

                        {isProcessing && (
                            <div className="processing-overlay">
                                <div className="spinner"></div>
                                <p>Scanning and extracting data...</p>
                            </div>
                        )}
                    </form>
                </section>

                <div className="divider">
                    <span>OR</span>
                </div>

                {/* Text Input Section */}
                <section className="text-section glass-panel">
                    <h2><FileText className="icon" /> Manual Input</h2>
                    <p className="subtitle">Paste email content directly below</p>

                    <form className="text-form" onSubmit={handleTextSubmit}>
                        <textarea
                            placeholder="Paste the email content, notes, or updates here..."
                            value={textInput}
                            onChange={(e) => setTextInput(e.target.value)}
                        ></textarea>
                        <button
                            type="submit"
                            className={`submit-btn ${!textInput.trim() ? 'disabled' : ''}`}
                            disabled={!textInput.trim() || isProcessing}
                        >
                            {isProcessing ? 'Analyzing...' : 'Extract Data'}
                        </button>
                    </form>
                </section>
            </div>
        </div>
    );
};

export default Home;
