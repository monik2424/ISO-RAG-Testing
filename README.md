# A Simple Document QA System using LangChain

Just a simple document question-answering system. Can be implemenmted to a a chatbot.s

## 💬 Usage

### CLI Commands
```bash
# Import documents
# --path: the path to your docs
# --collection: a name that you want to name the collection of your importeded docs
python chatdocs.py import --path docs/input/ --collection testdocs

# Simply ask one queation
python chatdocs.py ask --collection testdocs --question "how to make electricity systems cleaner?"

# Interactive mode - start continuous Q&A session
python chatdocs.py interactive --collection testdocs
# Type questions directly and press Enter
# Type 'exit', 'quit', or Ctrl+C to exit

# Manage collections
python chatdocs.py list
python chatdocs.py delete --collection testdocs
```

## 📁 Supported Formats
- PDF (.pdf)
- Markdown (.md, .markdown)
- Plain text (.txt) 