import React from 'react';
import TopProfileNav from './TopProfileNav';
import FileUploadCard from './FileUploadCard';
import ManualInputCard from './ManualInputCard';
import './InputSourcePage.css';

const InputSourcePage = () => {
    const handleFileProcess = (file) => {
        console.log("File processed:", file.name);
    };

    const handleTextProcess = (text) => {
        console.log("Text processed length:", text.length);
    };

    return (
        <div className="input-source-page">
            <TopProfileNav />

            <header className="page-header">
                <h1 className="page-title">Input Source</h1>
                <p className="page-subtitle">Upload a document, image, or paste text to extract email insights.</p>
            </header>

            <div className="split-layout">
                <div className="card-wrapper">
                    <FileUploadCard onFileProcess={handleFileProcess} />
                </div>

                <div className="divider-col">
                    <div className="divider-line"></div>
                    <div className="divider-text">OR</div>
                </div>

                <div className="card-wrapper">
                    <ManualInputCard onProcessText={handleTextProcess} />
                </div>
            </div>
        </div>
    );
};

export default InputSourcePage;
