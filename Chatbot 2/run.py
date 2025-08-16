#!/usr/bin/env python3
"""
Startup script for the Dual AI Chatbot
Handles dependency checking and graceful startup
"""

import sys
import subprocess
import importlib.util

def check_dependencies():
    """Check if all required dependencies are installed"""
    required_packages = [
        'flask',
        'flask_cors',
        'numpy',
        'sklearn',
        'werkzeug'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        spec = importlib.util.find_spec(package)
        if spec is None:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n📦 Installing dependencies...")
        
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print("✅ Dependencies installed successfully!")
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies. Please run:")
            print("   pip install -r requirements.txt")
            return False
    
    return True

def main():
    """Main startup function"""
    print("🤖 Dual AI Chatbot - Starting up...")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        return
    
    print(f"✅ Python version: {sys.version.split()[0]}")
    
    # Check dependencies
    if not check_dependencies():
        return
    
    print("✅ All dependencies are available")
    
    # Import and run the Flask app
    try:
        from app import app
        print("✅ Flask application loaded successfully")
        print("\n🚀 Starting the chatbot server...")
        print("📍 Server will be available at: http://localhost:5000")
        print("🛑 Press Ctrl+C to stop the server")
        print("=" * 50)
        
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except ImportError as e:
        print(f"❌ Failed to import Flask app: {e}")
        print("   Make sure app.py exists and is properly formatted")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Chatbot server stopped. Goodbye!")
    except Exception as e:
        print(f"\n❌ Startup failed: {e}")
        sys.exit(1)
