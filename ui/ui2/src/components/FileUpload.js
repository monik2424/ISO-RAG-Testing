import React, { useRef } from "react";
import axios from "axios";
import styles from "./FileUpload.module.css";

export default function FileUpload({ setStatus, activeChat, setChats }) {
  const fileInput = useRef();

  const handleUpload = async () => {
    const files = fileInput.current.files;
    if (!files.length) {
      setStatus("Please select files to upload.");
      return;
    }
    const formData = new FormData();
    for (let file of files) formData.append("files", file);
    formData.append("collection", `chat-${activeChat}`);

    setStatus("Uploading files...");
    try {
      const res = await axios.post("http://localhost:5000/api/upload", formData, {
        timeout: 600000,
      });
      setStatus(res.data.message || "Upload successful!");
      setChats((prev) => {
        const updated = [...prev];
        updated[activeChat].messages.push({
          text: "✅ " + (res.data.message || "Files uploaded."),
          isUser: false,
        });
        return updated;
      });
    } catch (err) {
      setStatus("Upload failed: " + (err.response?.data?.error || err.message));
    }
  };

  return (
    <div className={styles.uploadArea}>
      <input type="file" multiple ref={fileInput} />
      <button onClick={handleUpload}>Upload</button>
    </div>
  );
}
