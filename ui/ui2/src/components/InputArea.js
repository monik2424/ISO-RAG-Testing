import React, { useState } from "react";
import axios from "axios";
import styles from "./InputArea.module.css";

export default function InputArea({ setChats, activeChat, setStatus }) {
  const [input, setInput] = useState("");

  const sendMessage = async () => {
    if (!input.trim()) return;
    setChats((prev) => {
      const updated = [...prev];
      updated[activeChat].messages.push({ text: input, isUser: true });
      return updated;
    });
    setStatus("Asking...");
    setInput("");
    try {
      const res = await axios.post("http://localhost:5000/api/ask", {
        question: input,
        collection: `chat-${activeChat}`,
      });
      setChats((prev) => {
        const updated = [...prev];
        updated[activeChat].messages.push({
          text: res.data.answer || "No answer.",
          isUser: false,
        });
        return updated;
      });
      setStatus("Answered!");
    } catch (err) {
      setStatus("Error: " + (err.response?.data?.error || err.message));
      setChats((prev) => {
        const updated = [...prev];
        updated[activeChat].messages.push({
          text: "❌ Sorry, I encountered an error.",
          isUser: false,
        });
        return updated;
      });
    }
  };

  return (
    <div className={styles.inputArea}>
      <input
        type="text"
        placeholder="Ask a question..."
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onKeyDown={(e) => e.key === "Enter" && sendMessage()}
      />
      <button onClick={sendMessage}>Send</button>
    </div>
  );
}
