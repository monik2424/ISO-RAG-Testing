import React, { useState } from 'react';
import styles from './CollectionSelector.module.css';

const CollectionSelector = ({ 
  collections, 
  selectedCollection, 
  onCollectionSelect, 
  onCollectionDelete,
  onCollectionAdd 
}) => {
  const [showAddForm, setShowAddForm] = useState(false);
  const [newCollectionName, setNewCollectionName] = useState('');

  const handleAddCollection = async () => {
    if (newCollectionName.trim()) {
      const success = await onCollectionAdd(newCollectionName.trim());
      if (success) {
        setNewCollectionName('');
        setShowAddForm(false);
      }
      // If failed, keep the form open so user can try again
    }
  };

  const handleDeleteCollection = (collectionName) => {
    if (window.confirm(`Are you sure you want to delete collection "${collectionName}"?`)) {
      onCollectionDelete(collectionName);
    }
  };

  return (
    <div className={styles.collectionSelector}>
      <div className={styles.header}>
        <h3>Collections</h3>
        <button 
          className={styles.addButton}
          onClick={() => setShowAddForm(true)}
        >
          +
        </button>
      </div>

      {showAddForm && (
        <div className={styles.addForm}>
          <input
            type="text"
            placeholder="Collection name"
            value={newCollectionName}
            onChange={(e) => setNewCollectionName(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleAddCollection()}
            autoFocus
          />
          <div className={styles.addFormButtons}>
            <button onClick={handleAddCollection}>Add</button>
            <button onClick={() => setShowAddForm(false)}>Cancel</button>
          </div>
        </div>
      )}

      <div className={styles.collectionList}>
        {collections.length === 0 ? (
          <p className={styles.noCollections}>No collections available</p>
        ) : (
          collections.map((collection) => (
            <div 
              key={collection} 
              className={`${styles.collectionItem} ${
                selectedCollection === collection ? styles.selected : ''
              }`}
            >
              <button
                className={styles.collectionButton}
                onClick={() => onCollectionSelect(collection)}
              >
                {collection}
              </button>
              <button
                className={styles.deleteButton}
                onClick={() => handleDeleteCollection(collection)}
                title="Delete collection"
              >
                ×
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default CollectionSelector; 