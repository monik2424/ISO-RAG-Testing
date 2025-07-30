#!/usr/bin/env python3
"""
Simple setup script for the Document Q&A Chatbot UI
"""

import os
import sys
import subprocess

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"Running: {description}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("✗ Python 3.8 or higher is required")
        print(f"Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✓ Python version {version.major}.{version.minor}.{version.micro} is compatible")
    return True

def check_env_file():
    """Check if .env file exists in parent directory"""
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env_file = os.path.join(parent_dir, '.env')
    
    if os.path.exists(env_file):
        print("✓ .env file found in parent directory")
        return True
    else:
        print("⚠ .env file not found in parent directory")
        print("Please create a .env file with your OpenAI API key:")
        print("OPENAI_API_KEY=your_api_key_here")
        return False

def main():
    """Main setup function"""
    print("Document Q&A Chatbot UI Setup")
    print("=" * 40)
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Check .env file
    check_env_file()
    
    # Install dependencies
    if not run_command("pip install -r requirements-ui.txt", "Installing Python dependencies"):
        return False
    
    print("\nSetup completed successfully!")
    print("\nTo start the chatbot:")
    print("1. Run: python app.py")
    print("2. Open: http://localhost:5000")
    print("3. Upload documents and start chatting!")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1) 