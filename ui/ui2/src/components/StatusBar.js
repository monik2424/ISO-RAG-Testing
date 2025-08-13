import React from "react";
import styles from "./StatusBar.module.css";

export default function StatusBar({ status }) {
  if (!status) return null;
  return <div className={styles.statusBar}>{status}</div>;
}
