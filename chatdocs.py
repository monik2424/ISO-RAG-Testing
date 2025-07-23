#!/usr/bin/env python3
import os
import sys
import argparse
import readline  # For better command line input handling

from embeddings import get_embedding_model
from vectordb import VectorDB
from qa import QAEngine


def import_documents(args):
    """
    Import documents into the vector database.
    
    Args:
        args: Command line arguments
    """
    # Check if path exists
    if not os.path.exists(args.path):
        print(f"Error: Path '{args.path}' does not exist")
        sys.exit(1)
    
    # Get embedding model
    embedding_model = get_embedding_model()
    
    # Create vector database
    vector_db = VectorDB(embedding_model, args.collection)
    
    # Import documents
    try:
        vector_db.import_documents(
            args.path,
            args.type,
            not args.no_split
        )
        print(f"Successfully imported documents to collection '{args.collection}'")
    except Exception as e:
        print(f"Error importing documents: {str(e)}")
        sys.exit(1)


def ask_question(args):
    """
    Ask a question to the QA engine.
    
    Args:
        args: Command line arguments
    """
    # Check if collection exists
    collections = VectorDB.list_collections()
    if args.collection not in collections:
        print(f"Error: Collection '{args.collection}' does not exist")
        print(f"Available collections: {', '.join(collections)}")
        sys.exit(1)
    
    # Get embedding model
    embedding_model = get_embedding_model()
    
    # Create QA engine
    qa_engine = QAEngine(
        embedding_model=embedding_model,
        collection_name=args.collection,
        k=args.k
    )
    
    # Ask question
    try:
        response = qa_engine.ask(args.question)
        print("\n" + qa_engine.format_response(response, show_sources=args.show_sources))
    except Exception as e:
        print(f"Error asking question: {str(e)}")
        sys.exit(1)


def interactive_mode(args):
    """
    Start interactive mode.
    
    Args:
        args: Command line arguments
    """
    # Check if collection exists
    collections = VectorDB.list_collections()
    if args.collection not in collections:
        print(f"Error: Collection '{args.collection}' does not exist")
        print(f"Available collections: {', '.join(collections)}")
        sys.exit(1)
    
    # Get embedding model
    embedding_model = get_embedding_model()
    
    # Create QA engine
    qa_engine = QAEngine(
        embedding_model=embedding_model,
        collection_name=args.collection,
        k=args.k
    )
    
    print(f"Interactive mode started. Using collection '{args.collection}'")
    print("Type 'exit', 'quit', or Ctrl+C to exit")
    print()
    
    try:
        while True:
            question = input("Question: ")
            
            if question.lower() in ["exit", "quit"]:
                break
            
            if not question.strip():
                continue
            
            try:
                response = qa_engine.ask(question)
                print("\n" + qa_engine.format_response(response, show_sources=args.show_sources))
                print()
            except Exception as e:
                print(f"Error: {str(e)}")
    except KeyboardInterrupt:
        print("\nExiting...")


def list_collections(args):
    """
    List available collections.
    
    Args:
        args: Command line arguments
    """
    collections = VectorDB.list_collections()
    if collections:
        print("Available collections:")
        for collection in collections:
            print(f"  - {collection}")
    else:
        print("No collections available")


def delete_collection(args):
    """
    Delete a collection.
    
    Args:
        args: Command line arguments
    """
    # Check if collection exists
    collections = VectorDB.list_collections()
    if args.collection not in collections:
        print(f"Error: Collection '{args.collection}' does not exist")
        print(f"Available collections: {', '.join(collections)}")
        sys.exit(1)
    
    # Confirm deletion
    if not args.force:
        confirm = input(f"Are you sure you want to delete collection '{args.collection}'? [y/N] ")
        if confirm.lower() != "y":
            print("Deletion cancelled")
            return
    
    # Delete collection
    try:
        VectorDB.delete_collection(args.collection)
        print(f"Collection '{args.collection}' deleted")
    except Exception as e:
        print(f"Error deleting collection: {str(e)}")
        sys.exit(1)


def main():
    """
    Main function.
    """
    parser = argparse.ArgumentParser(
        description="ChatDocs: Command-line document question-answering system"
    )
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Import command
    import_parser = subparsers.add_parser("import", help="Import documents")
    import_parser.add_argument("--path", required=True, help="Path to documents")
    import_parser.add_argument("--collection", required=True, help="Collection name")
    import_parser.add_argument("--type", choices=["pdf", "txt", "md"], default="pdf", help="Document type")
    import_parser.add_argument("--no-split", action="store_true", help="Do not split documents into chunks")
    
    # Ask command
    ask_parser = subparsers.add_parser("ask", help="Ask a question")
    ask_parser.add_argument("--collection", required=True, help="Collection name")
    ask_parser.add_argument("--question", required=True, help="Question to ask")
    ask_parser.add_argument("--k", type=int, default=None, help="Number of documents to retrieve")
    ask_parser.add_argument("--no-sources", dest="show_sources", action="store_false", help="Do not show sources")
    
    # Interactive command
    interactive_parser = subparsers.add_parser("interactive", help="Start interactive mode")
    interactive_parser.add_argument("--collection", required=True, help="Collection name")
    interactive_parser.add_argument("--k", type=int, default=None, help="Number of documents to retrieve")
    interactive_parser.add_argument("--no-sources", dest="show_sources", action="store_false", help="Do not show sources")
    
    # List command
    list_parser = subparsers.add_parser("list", help="List available collections")
    
    # Delete command
    delete_parser = subparsers.add_parser("delete", help="Delete a collection")
    delete_parser.add_argument("--collection", required=True, help="Collection name")
    delete_parser.add_argument("--force", action="store_true", help="Do not ask for confirmation")
    
    args = parser.parse_args()
    
    if args.command == "import":
        import_documents(args)
    elif args.command == "ask":
        ask_question(args)
    elif args.command == "interactive":
        interactive_mode(args)
    elif args.command == "list":
        list_collections(args)
    elif args.command == "delete":
        delete_collection(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main() 