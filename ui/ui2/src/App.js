import React, { useState, useEffect } from "react";
import axios from "axios";
import Sidebar from "./components/Sidebar";
import InputBar from "./components/InputBar";
import MessageList from "./components/MessageList";
import styles from "./App.module.css";

export default function App() {
  // Sidebar starts closed
  const [sidebarOpen, setSidebarOpen] = useState(false);
  // Chats: {id, name, messages, files}
  const [chats, setChats] = useState([
    { id: 1, name: "Chat 1", messages: [], files: [] }
  ]);
  const [activeChat, setActiveChat] = useState(0);
  const [inputText, setInputText] = useState("");
  const [isUploading, setIsUploading] = useState(false);
  
  // Collection management
  const [collections, setCollections] = useState([]);
  const [selectedCollection, setSelectedCollection] = useState("");

  // Load collections on component mount
  useEffect(() => {
    loadCollections();
  }, []);

  // Load available collections from backend
  const loadCollections = async () => {
    try {
      const response = await axios.get('http://localhost:5000/api/collections');
      setCollections(response.data.collections || []);
      if (response.data.collections && response.data.collections.length > 0) {
        setSelectedCollection(response.data.collections[0]);
      }
    } catch (error) {
      console.error('Failed to load collections:', error);
    }
  };

  // Delete collection
  const deleteCollection = async (collectionName) => {
    try {
      await axios.delete(`http://localhost:5000/api/collections/${collectionName}`);
      await loadCollections(); // Reload collections
      
      // If the deleted collection was selected, select the first available one
      if (selectedCollection === collectionName) {
        if (collections.length > 1) {
          const remainingCollections = collections.filter(c => c !== collectionName);
          setSelectedCollection(remainingCollections[0]);
        } else {
          setSelectedCollection("");
        }
      }
    } catch (error) {
      console.error('Failed to delete collection:', error);
    }
  };

  // Add new collection
  const addCollection = async (collectionName) => {
    try {
      // Call the backend to create the collection
      const response = await axios.post('http://localhost:5000/api/collections', {
        name: collectionName
      });
      
      if (response.data.error) {
        console.error('Failed to create collection:', response.data.error);
        // You could show an error message to the user here
        return false;
      }
      
      // Reload collections to get the updated list
      await loadCollections();
      setSelectedCollection(collectionName);
      return true;
    } catch (error) {
      console.error('Failed to add collection:', error);
      if (error.response?.data?.error) {
        console.error('Server error:', error.response.data.error);
      }
      return false;
    }
  };

  // Select collection
  const selectCollection = (collectionName) => {
    setSelectedCollection(collectionName);
  };

  // Add new chat and prompt for name
  const addNewChat = () => {
    const newId = Date.now();
    setChats((prev) => [
      ...prev,
      { id: newId, name: "", messages: [], files: [], editing: true }
    ]);
    setActiveChat(chats.length);
    setSidebarOpen(true);
    setInputText(""); // Clear input when creating new chat
  };

  // Rename chat
  const renameChat = (idx, newName) => {
    setChats((prev) => prev.map((c, i) => i === idx ? { ...c, name: newName, editing: false } : c));
  };

  // Start renaming existing chat
  const startRenamingChat = (idx) => {
    setChats((prev) => prev.map((c, i) => i === idx ? { ...c, editing: true } : c));
  };

  // Delete chat
  const deleteChat = (idx) => {
    setChats((prev) => prev.filter((_, i) => i !== idx));
    if (activeChat >= idx && activeChat > 0) {
      setActiveChat(activeChat - 1);
    } else if (activeChat === idx && chats.length === 1) {
      setActiveChat(0);
    }
  };

  // Handle file selection (just store files, don't upload yet)
  const handleFileSelection = (files) => {
    if (!files || files.length === 0) return;
    
    // Store files in state
    setChats((prev) => prev.map((c, i) =>
      i === activeChat ? { ...c, files: Array.from(files) } : c
    ));
  };

  // Handle file removal
  const handleFileRemoval = (fileIndex) => {
    setChats((prev) => prev.map((c, i) =>
      i === activeChat ? { 
        ...c, 
        files: c.files.filter((_, idx) => idx !== fileIndex) 
      } : c
    ));
  };

  // Handle file upload for active chat
  const handleFileUpload = async (files) => {
    if (!files || files.length === 0) return;
    if (!selectedCollection) {
      console.error('No collection selected');
      return;
    }

    setIsUploading(true);

    // Upload files to backend
    try {
      const formData = new FormData();
      for (let file of files) {
        formData.append('files', file);
      }
      formData.append('collection', selectedCollection);

      const response = await axios.post('http://localhost:5000/api/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        timeout: 600000 // 10 minute timeout for large files
      });

      if (response.data.error) {
        console.error('Upload failed:', response.data.error);
        // Add error message to chat
        setChats((prev) => prev.map((c, i) =>
          i === activeChat ? { 
            ...c, 
            messages: [...c.messages, { 
              text: `❌ Upload failed: ${response.data.error}`, 
              isUser: false 
            }] 
          } : c
        ));
      } else {
        // Add success message to chat
        setChats((prev) => prev.map((c, i) =>
          i === activeChat ? { 
            ...c, 
            messages: [...c.messages, { 
              text: `✅ ${response.data.message}`, 
              isUser: false 
            }] 
          } : c
        ));
      }
    } catch (error) {
      console.error('Upload error:', error);
      // Add error message to chat
      setChats((prev) => prev.map((c, i) =>
        i === activeChat ? { 
          ...c, 
          messages: [...c.messages, { 
            text: `❌ Upload failed: ${error.message}`, 
            isUser: false 
          }] 
        } : c
      ));
    } finally {
      setIsUploading(false);
      // Clear files from chat state after upload attempt (success or failure)
      setChats((prev) => prev.map((c, i) =>
        i === activeChat ? { ...c, files: [] } : c
      ));
    }
  };

  // Handle switching chats
  const handleChatSwitch = (idx) => {
    setActiveChat(idx);
    setInputText(""); // Clear input when switching chats
  };

  // Handle sending message
  const handleSendMessage = async (message) => {
    if (!message.trim()) return;
    if (!selectedCollection) {
      console.error('No collection selected');
      return;
    }
    
    // Add user message to chat
    setChats((prev) => prev.map((c, i) =>
      i === activeChat ? { ...c, messages: [...c.messages, { text: message, isUser: true }] } : c
    ));
    setInputText(""); // Clear input after sending

    // Add loading message
    setChats((prev) => prev.map((c, i) =>
      i === activeChat ? { 
        ...c, 
        messages: [...c.messages, { 
          text: "", 
          isUser: false, 
          isLoading: true 
        }] 
      } : c
    ));

    // Send message to backend
    try {
      const response = await axios.post('http://localhost:5000/api/ask', {
        question: message,
        collection: selectedCollection
      });

      // Remove loading message and add response
      setChats((prev) => prev.map((c, i) =>
        i === activeChat ? { 
          ...c, 
          messages: c.messages.filter(msg => !msg.isLoading).concat([{
            text: response.data.error ? `❌ Error: ${response.data.error}` : response.data.answer,
            isUser: false
          }])
        } : c
      ));
    } catch (error) {
      console.error('Error sending message:', error);
      // Remove loading message and add error
      setChats((prev) => prev.map((c, i) =>
        i === activeChat ? { 
          ...c, 
          messages: c.messages.filter(msg => !msg.isLoading).concat([{
            text: `❌ Error: ${error.response?.data?.error || error.message}`,
            isUser: false
          }])
        } : c
      ));
    }
  };

  return (
    <div className={styles.root}>
      <Sidebar
        open={sidebarOpen}
        setOpen={setSidebarOpen}
        chats={chats}
        setChats={setChats}
        activeChat={activeChat}
        setActiveChat={handleChatSwitch}
        addNewChat={addNewChat}
        renameChat={renameChat}
        startRenamingChat={startRenamingChat}
        deleteChat={deleteChat}
        collections={collections}
        selectedCollection={selectedCollection}
        onCollectionSelect={selectCollection}
        onCollectionDelete={deleteCollection}
        onCollectionAdd={addCollection}
      />
      <main className={`${styles.mainContent} ${sidebarOpen ? styles.sidebarExpanded : ''}`}>
        <div className={styles.chatArea}>
          <MessageList messages={chats[activeChat]?.messages || []} />
        </div>
        <InputBar
          files={chats[activeChat]?.files || []}
          onFileSelection={handleFileSelection}
          onFileRemoval={handleFileRemoval}
          onFileUpload={handleFileUpload}
          inputText={inputText}
          setInputText={setInputText}
          onSendMessage={handleSendMessage}
          isUploading={isUploading}
        />
      </main>
    </div>
  );
}
