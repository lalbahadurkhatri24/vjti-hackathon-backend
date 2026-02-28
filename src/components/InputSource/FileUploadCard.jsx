import React, { useState } from 'react';
import { UploadCloud, FileText, Image as ImageIcon } from 'lucide-react';
import './FileUploadCard.css';

const FileUploadCard = ({ onFileProcess }) => {
    const [dragActive, setDragActive] = useState(false);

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
            if (onFileProcess) onFileProcess(e.dataTransfer.files[0]);
        }
    };

    const handleChange = (e) => {
        e.preventDefault();
        if (e.target.files && e.target.files[0]) {
            if (onFileProcess) onFileProcess(e.target.files[0]);
        }
    };

    return (
        <div className="card-container">
            <div className="card-header">
                <h2 className="card-title">
                    <UploadCloud className="card-title-icon" size={20} />
                    File Upload
                </h2>
                <p className="card-subtitle">Supported formats: PDF, JPG, PNG, TXT</p>
            </div>

            <label
                className={`drop-zone ${dragActive ? 'drag-active' : ''}`}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
                htmlFor="file-upload-input"
            >
                <div className="upload-icons-group">
                    <FileText size={40} className="side-icon" strokeWidth={1.5} />
                    <UploadCloud size={56} className="main-icon" strokeWidth={1.5} />
                    <ImageIcon size={40} className="side-icon" strokeWidth={1.5} />
                </div>
                <h3 className="drop-zone-text">Drag & Drop or click to browse</h3>
                <p className="drop-zone-subtext">Maximum file size: 10MB</p>
            </label>

            <input
                type="file"
                id="file-upload-input"
                className="hidden-file-input"
                multiple={false}
                onChange={handleChange}
                accept=".pdf,.jpg,.jpeg,.png,.txt"
            />
        </div>
    );
};

export default FileUploadCard;
