import React from "react";
import MessageList from "./MessageList";
import FileUpload from "./FileUpload";
import InputArea from "./InputArea";
import styles from "./ChatArea.module.css";

export default function ChatArea({ chat, setChats, activeChat, setStatus }) {
  return (
    <div className={styles.chatArea}>
      <FileUpload setStatus={setStatus} activeChat={activeChat} setChats={setChats} />
      <MessageList messages={chat.messages} />
      <InputArea setChats={setChats} activeChat={activeChat} setStatus={setStatus} />
    </div>
  );
}
