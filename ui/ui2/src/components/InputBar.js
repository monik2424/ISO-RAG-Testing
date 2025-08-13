import React, { useRef, useState } from "react";
import styles from "./InputBar.module.css";

export default function InputBar({ files, onFileSelection, onFileRemoval, onFileUpload, inputText, setInputText, onSendMessage, isUploading }) {
  const [showTooltip, setShowTooltip] = useState(false);
  const fileInput = useRef();

  const handleFileChange = (e) => {
    onFileSelection(e.target.files);
  };

  // Reset file input when files are cleared (after upload attempt)
  React.useEffect(() => {
    if (files.length === 0 && fileInput.current) {
      fileInput.current.value = '';
    }
  }, [files.length]);

  const handleSend = () => {
    const hasText = inputText.trim();
    const hasFiles = files && files.length > 0;
    
    if (hasText || hasFiles) {
      if (hasFiles) {
        onFileUpload(files);
      }
      if (hasText) {
        onSendMessage(inputText);
      }
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className={styles.inputBarWrapper}>
      <div className={styles.inputBar}>
        <div className={styles.left}>
          <button
            className={styles.addFile}
            onMouseEnter={() => setShowTooltip(true)}
            onMouseLeave={() => setShowTooltip(false)}
            onClick={() => fileInput.current && fileInput.current.click()}
            aria-label="Add files"
            disabled={isUploading}
          >
            {isUploading ? (
              <div className={styles.loadingDots}>
                <span></span>
                <span></span>
                <span></span>
              </div>
            ) : "+"}
          </button>
          {showTooltip && (
            <div className={styles.tooltip}>Add files</div>
          )}
          <input
            type="file"
            multiple
            ref={fileInput}
            style={{ display: "none" }}
            onChange={handleFileChange}
          />
          {/* Show selected file names */}
          {files && files.length > 0 && (
            <div className={styles.fileList}>
              {Array.from(files).map((file, idx) => (
                <span key={idx} className={styles.fileName}>
                  {file.name}
                  <button
                    className={styles.removeFileBtn}
                    onClick={() => onFileRemoval(idx)}
                    aria-label={`Remove ${file.name}`}
                  >
                    ×
                  </button>
                </span>
              ))}
            </div>
          )}
        </div>
        <input
          className={styles.input}
          type="text"
          placeholder="Ask me anything..."
          value={inputText}
          onChange={e => setInputText(e.target.value)}
          onKeyDown={handleKeyDown}
        />
        <button 
          className={styles.sendBtn} 
          aria-label="Send"
          onClick={handleSend}
        >
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#007bff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="22" y1="2" x2="11" y2="13"></line><polygon points="22 2 15 22 11 13 2 9 22 2"></polygon></svg>
        </button>
      </div>
    </div>
  );
}