from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import sys
import tempfile
import shutil
import gc
import threading
from werkzeug.utils import secure_filename
import chromadb

# Add parent directory to path to import the chatbot modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import config first to ensure environment variables are loaded
import config
from embeddings import get_embedding_model
from vectordb import VectorDB
from qa import QAEngine
from langchain_chroma import Chroma
from config import VECTOR_DB_PATH

app = Flask(__name__, static_folder='build', static_url_path='')
CORS(app, origins=['http://localhost:5000', 'http://127.0.0.1:5000', 'http://localhost:3000'], supports_credentials=True)

# Configure upload settings
UPLOAD_FOLDER = 'temp_uploads'
ALLOWED_EXTENSIONS = {'pdf', 'md', 'markdown', 'txt'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def serve():
    return send_from_directory('.', 'simple-test.html')

@app.route('/health')
def health_check():
    """Simple health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'Server is running'})

@app.route('/api/collections', methods=['GET'])
def get_collections():
    """Get list of available collections"""
    try:
        collections = VectorDB.list_collections()
        return jsonify({'collections': collections})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/collections', methods=['POST'])
def create_collection():
    """Create a new collection"""
    try:
        data = request.get_json()
        collection_name = data.get('name')
        
        if not collection_name:
            return jsonify({'error': 'Collection name is required'}), 400
        
        # Check for naming restrictions
        if not collection_name.strip():
            return jsonify({'error': 'Collection name cannot be empty'}), 400
        
        # Check for invalid characters (ChromaDB restrictions)
        invalid_chars = ['/', '\\', ':', '*', '?', '"', '<', '>', '|']
        for char in invalid_chars:
            if char in collection_name:
                return jsonify({'error': f'Collection name cannot contain: {char}'}), 400
        
        # Additional ChromaDB restrictions - collection names must be valid identifiers
        if collection_name.startswith('-') or collection_name.startswith('_'):
            return jsonify({'error': 'Collection name cannot start with - or _'}), 400
        
        # Check for spaces and convert to underscores if needed
        if ' ' in collection_name:
            collection_name = collection_name.replace(' ', '_')
        
        # Check if collection already exists
        existing_collections = VectorDB.list_collections()
        if collection_name in existing_collections:
            return jsonify({'error': f'Collection "{collection_name}" already exists'}), 409
        
        # Create the collection by initializing it with an empty embedding
        # This is a workaround since ChromaDB doesn't have a direct "create collection" method
        # We'll create it by adding a temporary document and then removing it
        from embeddings import get_embedding_model
        embedding_model = get_embedding_model()
        
        # Create a temporary VectorDB instance to initialize the collection
        temp_vectordb = VectorDB(embedding_model, collection_name)
        
        # Add a temporary document to create the collection
        from langchain_core.documents import Document
        temp_doc = Document(page_content="TEMP_DOCUMENT_FOR_COLLECTION_CREATION", metadata={"source": "temp"})
        
        Chroma.from_documents(
            documents=[temp_doc],
            embedding=embedding_model,
            client=temp_vectordb.client,
            collection_name=collection_name
        )
        
        # Now delete the temporary document
        client = chromadb.PersistentClient(path=VECTOR_DB_PATH)
        collection = client.get_collection(collection_name)
        collection.delete(where={"source": "temp"})
        
        return jsonify({'message': f'Collection "{collection_name}" created successfully', 'name': collection_name}), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ask', methods=['POST'])
def ask_question():
    """Ask a question to the QA engine"""
    try:
        data = request.get_json()
        question = data.get('question')
        collection = data.get('collection')
        
        if not question or not collection:
            return jsonify({'error': 'Question and collection are required'}), 400
        
        # Check if collection exists
        collections = VectorDB.list_collections()
        if collection not in collections:
            return jsonify({'error': f'Collection "{collection}" does not exist'}), 404
        
        # Get embedding model
        embedding_model = get_embedding_model()
        
        # Create QA engine
        qa_engine = QAEngine(
            embedding_model=embedding_model,
            collection_name=collection,
            k=3
        )
        
        # Ask question
        response = qa_engine.ask(question)
        
        # Format response
        formatted_response = qa_engine.format_response(response, show_sources=True)
        
        # Extract answer and sources
        lines = formatted_response.split('\n')
        answer = ''
        sources = []
        
        for line in lines:
            if line.startswith('Answer:'):
                answer = line.replace('Answer:', '').strip()
            elif line.startswith('Sources:'):
                # Extract source information
                source_lines = [l.strip() for l in lines[lines.index(line)+1:] if l.strip()]
                sources = source_lines[:3]  # Limit to first 3 sources
                break
        
        return jsonify({
            'answer': answer,
            'sources': sources,
            'full_response': formatted_response
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/upload', methods=['POST'])
def upload_files():
    """Upload files to a collection"""
    try:
        print(f"Upload request received: {request.method}")
        print(f"Request headers: {dict(request.headers)}")
        print(f"Request files: {request.files}")
        print(f"Request form: {request.form}")
        
        if 'files' not in request.files:
            print("No files in request.files")
            return jsonify({'error': 'No files provided'}), 400
        
        files = request.files.getlist('files')
        collection = request.form.get('collection', './testdocs')
        
        print(f"Files found: {len(files)}")
        print(f"Collection: {collection}")
        
        if not files or all(file.filename == '' for file in files):
            print("No valid files selected")
            return jsonify({'error': 'No files selected'}), 400
        
        # Create temporary directory for uploads
        temp_dir = os.path.join(UPLOAD_FOLDER, collection)
        if not os.path.exists(temp_dir):
            os.makedirs(temp_dir)
        
        uploaded_files = []
        
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(temp_dir, filename)
                file.save(filepath)
                uploaded_files.append(filename)
                print(f"Saved file: {filename}")
        
        if not uploaded_files:
            print("No valid files uploaded")
            return jsonify({'error': 'No valid files uploaded'}), 400
        
        try:
            # Import documents to vector database
            print("Getting embedding model...")
            embedding_model = get_embedding_model()
            print("Creating vector database...")
            vector_db = VectorDB(embedding_model, collection)
            
            # Determine document type based on uploaded files
            doc_type = 'pdf'  # Default to PDF
            for filename in uploaded_files:
                ext = filename.lower().split('.')[-1]
                if ext == 'txt':
                    doc_type = 'txt'
                    break
                elif ext in ['md', 'markdown']:
                    doc_type = 'md'
                    break
            
            print(f"Importing documents with type: {doc_type}")
            vector_db.import_documents(temp_dir, doc_type, True)
            print("Document import completed successfully")
            
            # Force garbage collection to free memory
            gc.collect()
            
            print("Document processing completed successfully")
            
        except Exception as e:
            print(f"Error during document processing: {str(e)}")
            # Clean up temporary files even if processing failed
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            return jsonify({'error': f'Document processing failed: {str(e)}'}), 500
        
        # Clean up temporary files
        try:
            shutil.rmtree(temp_dir)
            print("Temporary files cleaned up")
        except Exception as e:
            print(f"Warning: Could not clean up temp files: {str(e)}")
        
        print(f"Upload successful: {len(uploaded_files)} files to collection {collection}")
        
        response_data = {
            'message': f'Successfully uploaded {len(uploaded_files)} files to collection "{collection}"',
            'files': uploaded_files,
            'collection': collection
        }
        
        print(f"Returning response: {response_data}")
        print("Sending response to client...")
        
        # Force flush to ensure response is sent
        import sys
        sys.stdout.flush()
        
        # Ensure the response is sent
        response = jsonify(response_data)
        response.status_code = 200
        print("Response prepared, returning to client...")
        return response
        
    except Exception as e:
        print(f"Upload error: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        print("Upload request completed")

@app.route('/api/collections/<collection_name>', methods=['DELETE'])
def delete_collection(collection_name):
    """Delete a collection"""
    try:
        collections = VectorDB.list_collections()
        if collection_name not in collections:
            return jsonify({'error': f'Collection "{collection_name}" does not exist'}), 404
        
        # Delete collection
        VectorDB.delete_collection(collection_name)
        
        return jsonify({'message': f'Collection "{collection_name}" deleted successfully'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def not_found(e):
    return send_from_directory('.', 'simple-test.html')

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000, use_reloader=False, threaded=True) 