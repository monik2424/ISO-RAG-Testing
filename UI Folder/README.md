# Document Q&A Chatbot UI

A simple web interface for the Document Q&A Chatbot system. This provides an easy way to interact with your document collections through a browser.

## Features

- Document upload (PDF, Markdown, TXT files)
- Interactive chat interface
- Collection management
- Simple, clean design
- No complex setup required

## Quick Start

### Prerequisites

- Python 3.8 or higher
- The main chatbot backend (parent directory)

### Installation

1. Install Python dependencies:
   ```bash
   pip install -r requirements-ui.txt
   ```

2. Set up your OpenAI API key:
   Create a `.env` file in the parent directory with:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```

### Running the Application

1. Start the Flask server:
   ```bash
   python app.py
   ```

2. Open your browser and go to:
   ```
   http://localhost:5000
   ```

3. You should see the chatbot interface with:
   - File upload section
   - Chat interface
   - Status showing "Backend is running!"

## Usage

### Uploading Documents

1. Click "Choose Files" in the upload section
2. Select PDF, Markdown, or text files
3. Click "Upload Files"
4. Wait for the success message

### Asking Questions

1. Type your question in the chat input
2. Press Enter or click "Send"
3. The chatbot will answer based on your uploaded documents

### Managing Collections

- Collections are automatically created when you upload documents
- The system uses a default collection for simplicity

## File Structure

```
UI Folder/
├── app.py              # Flask backend API
├── simple-test.html    # Simple web interface
├── requirements-ui.txt # Python dependencies
└── README.md          # This file
```

## API Endpoints

- `GET /` - Main web interface
- `GET /api/collections` - List available collections
- `POST /api/ask` - Ask a question
- `POST /api/upload` - Upload documents

## Troubleshooting

- **"Backend is not running"**: Make sure you started `python app.py`
- **Upload failures**: Check that your files are PDF, MD, or TXT format
- **API errors**: Verify your OpenAI API key is set correctly

## What This Does

This creates a bridge between your existing Python chatbot backend and a simple web interface. Users can:

1. Upload documents through the browser
2. Ask questions about those documents
3. Get answers with source references

The interface is intentionally simple to ensure it works reliably without complex dependencies.

## Next Steps

If you want a more advanced interface with React, you can:
1. Install Node.js
2. Run `npm install` to install React dependencies
3. Build the full React interface

But for now, this simple version provides all the core functionality you need. 