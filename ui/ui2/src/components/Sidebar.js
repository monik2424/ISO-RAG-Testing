import React, { useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import styles from "./Sidebar.module.css";
import CollectionSelector from "./CollectionSelector";

// Separate menu component that renders outside the sidebar
function ChatMenu({ isVisible, position, onRename, onDelete, onClose }) {
  if (!isVisible) return null;

  return (
    <div 
      className={styles.menu}
      style={{
        position: 'fixed',
        left: position.x,
        top: position.y,
        zIndex: 9999
      }}
    >
      <button onClick={onRename}>Rename</button>
      <button onClick={onDelete}>Delete</button>
    </div>
  );
}

export default function Sidebar({ 
  open, 
  setOpen, 
  chats, 
  setChats, 
  activeChat, 
  setActiveChat, 
  addNewChat, 
  renameChat, 
  startRenamingChat, 
  deleteChat,
  collections,
  selectedCollection,
  onCollectionSelect,
  onCollectionDelete,
  onCollectionAdd
}) {
  const inputRefs = useRef([]);
  const [showTooltip, setShowTooltip] = useState(false);
  const [showMenu, setShowMenu] = useState(null);
  const [menuPosition, setMenuPosition] = useState({ x: 0, y: 0 });

  // Focus input when editing
  React.useEffect(() => {
    chats.forEach((chat, idx) => {
      if (chat.editing && inputRefs.current[idx]) {
        inputRefs.current[idx].focus();
      }
    });
  }, [chats]);

  const handleMenuClick = (e, idx) => {
    e.stopPropagation();
    
    if (showMenu === idx) {
      setShowMenu(null);
    } else {
      // Calculate position for the menu
      const rect = e.currentTarget.getBoundingClientRect();
      const x = rect.right + 10; // 10px to the right of the button
      const y = rect.top;
      
      setMenuPosition({ x, y });
      setShowMenu(idx);
    }
  };

  const handleRename = (idx) => {
    setShowMenu(null);
    startRenamingChat(idx);
  };

  const handleDelete = (idx) => {
    setShowMenu(null);
    deleteChat(idx);
  };

  // Close menu when clicking outside
  React.useEffect(() => {
    const handleClickOutside = (event) => {
      if (showMenu !== null && !event.target.closest(`.${styles.menuButton}`) && !event.target.closest(`.${styles.menu}`)) {
        setShowMenu(null);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [showMenu]);

  return (
    <aside className={`${styles.sidebar} ${open ? styles.expanded : styles.collapsed}`}>
      <div className={styles.topBar}>
        <button
          className={styles.hamburger}
          onClick={() => setOpen((o) => !o)}
          aria-label={open ? "Collapse sidebar" : "Expand sidebar"}
        >
          <span />
          <span />
          <span />
        </button>
        <AnimatePresence mode="wait">
          {open && (
            <motion.div 
              className={styles.newChatWrapper}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -20 }}
              transition={{ duration: 0.3, ease: "easeInOut" }}
            >
              <button
                className={styles.newChat}
                onMouseEnter={() => setShowTooltip(true)}
                onMouseLeave={() => setShowTooltip(false)}
                aria-label="New chat"
                onClick={addNewChat}
              >
                +
              </button>
              {showTooltip && (
                <div className={styles.tooltip}>New chat</div>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </div>
      <AnimatePresence mode="wait">
        {open && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 20 }}
            transition={{ duration: 0.3, ease: "easeInOut" }}
          >
            <CollectionSelector
              collections={collections}
              selectedCollection={selectedCollection}
              onCollectionSelect={onCollectionSelect}
              onCollectionDelete={onCollectionDelete}
              onCollectionAdd={onCollectionAdd}
            />
          </motion.div>
        )}
      </AnimatePresence>
      <AnimatePresence mode="wait">
        {open && (
          <motion.ul 
            className={styles.chatList}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 20 }}
            transition={{ duration: 0.3, ease: "easeInOut" }}
          >
            {chats.map((chat, idx) => (
              <motion.li
                key={chat.id}
                className={idx === activeChat ? styles.active : ""}
                onClick={() => setActiveChat(idx)}
                initial={{ opacity: 0, x: -30 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -30 }}
                transition={{ duration: 0.25, ease: "easeInOut", delay: 0.05 + (idx * 0.02) }}
              >
              {chat.editing ? (
                <input
                  ref={el => inputRefs.current[idx] = el}
                  className={styles.renameInput}
                  value={chat.name}
                  onChange={e => {
                    setChats((prev) => prev.map((c, i) => 
                      i === idx ? { ...c, name: e.target.value } : c
                    ));
                  }}
                  onBlur={() => {
                    if (chat.name.trim()) {
                      renameChat(idx, chat.name.trim());
                    } else {
                      setChats((prev) => prev.map((c, i) => 
                        i === idx ? { ...c, editing: false } : c
                      ));
                    }
                  }}
                  onKeyDown={e => {
                    if (e.key === "Enter" && chat.name.trim()) {
                      renameChat(idx, chat.name.trim());
                    } else if (e.key === "Escape") {
                      setChats((prev) => prev.map((c, i) => 
                        i === idx ? { ...c, editing: false } : c
                      ));
                    }
                  }}
                  placeholder="Enter chat name"
                  maxLength={32}
                />
              ) : (
                <div className={styles.chatItem}>
                  <span className={styles.chatName}>{chat.name || "(unnamed)"}</span>
                  <button
                    className={styles.menuButton}
                    onClick={(e) => handleMenuClick(e, idx)}
                    aria-label="Chat options"
                  >
                    ⋯
                  </button>

                </div>
              )}
            </motion.li>
          ))}
          </motion.ul>
        )}
      </AnimatePresence>
      
      {/* Logo at bottom */}
      <div className={styles.logoSection}>
        <motion.img 
          src="/pebblesai logo.jpg" 
          alt="PebblesAI Logo" 
          className={styles.logo}
          animate={{
            width: open ? "48px" : "0px",
            height: open ? "48px" : "0px",
            opacity: open ? 1 : 0
          }}
          transition={{ duration: 0.3, ease: "easeInOut" }}
        />
      </div>
      
      {/* Render menu outside sidebar */}
      <ChatMenu
        isVisible={showMenu !== null}
        position={menuPosition}
        onRename={() => handleRename(showMenu)}
        onDelete={() => handleDelete(showMenu)}
        onClose={() => setShowMenu(null)}
      />
    </aside>
  );
}
