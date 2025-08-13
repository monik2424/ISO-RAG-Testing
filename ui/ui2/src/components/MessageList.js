import React, { useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import styles from "./MessageList.module.css";

export default function MessageList({ messages }) {
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  return (
    <div className={styles.messageList}>
      <AnimatePresence>
        {messages.map((msg, idx) => (
          <motion.div
            key={idx}
            className={msg.isUser ? styles.user : styles.bot}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.3 }}
          >
            {msg.isLoading ? (
              <div className={styles.loadingDots}>
                <span></span>
                <span></span>
                <span></span>
              </div>
            ) : (
              msg.text
            )}
          </motion.div>
        ))}
      </AnimatePresence>
      <div ref={endRef} />
    </div>
  );
}
