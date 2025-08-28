#!/usr/bin/env python3
"""
Environment setup script for ChatRoomAI
This script helps you configure the required environment variables
"""

import os
import sys

def check_env():
    """Check if environment variables are set correctly"""
    print("🔍 Checking ChatRoomAI environment configuration...")
    print("=" * 50)
    
    # Check GROQ_API_KEY
    groq_key = os.getenv("GROQ_API_KEY")
    if groq_key and groq_key != "your_groq_api_key_here":
        print("✅ GROQ_API_KEY is set")
        print(f"   Key: {groq_key[:8]}...{groq_key[-4:]}")
    else:
        print("❌ GROQ_API_KEY is not set or is default value")
        print("   Please set your Groq API key in the .env file")
        return False
    
    # Check other optional variables
    chroma_path = os.getenv("CHROMA_DB_PATH", "./chroma_db")
    host = os.getenv("HOST", "0.0.0.0")
    port = os.getenv("PORT", "8000")
    
    print(f"✅ CHROMA_DB_PATH: {chroma_path}")
    print(f"✅ HOST: {host}")
    print(f"✅ PORT: {port}")
    
    return True

def create_env_file():
    """Create .env file from template if it doesn't exist"""
    if os.path.exists(".env"):
        print("✅ .env file already exists")
        return True
    
    if os.path.exists("env_example.txt"):
        print("📝 Creating .env file from template...")
        try:
            with open("env_example.txt", "r") as template:
                content = template.read()
            
            with open(".env", "w") as env_file:
                env_file.write(content)
            
            print("✅ .env file created successfully")
            print("⚠️  IMPORTANT: Edit .env file and add your actual GROQ_API_KEY")
            return True
        except Exception as e:
            print(f"❌ Error creating .env file: {e}")
            return False
    else:
        print("❌ env_example.txt not found")
        return False

def main():
    """Main setup function"""
    print("🚀 ChatRoomAI Environment Setup")
    print("=" * 50)
    
    # Create .env file if needed
    if not create_env_file():
        return
    
    print("\n" + "=" * 50)
    
    # Check environment
    if check_env():
        print("\n🎉 Environment is properly configured!")
        print("\nNext steps:")
        print("1. Make sure your GROQ_API_KEY is correct in .env")
        print("2. Place a default PDF at: default_document.pdf")
        print("3. Test imports: python test_imports.py")
        print("4. Start backend: python main.py")
    else:
        print("\n⚠️  Environment needs configuration:")
        print("1. Edit .env file and set your GROQ_API_KEY")
        print("2. Get your API key from: https://console.groq.com/")
        print("3. Run this script again to verify")

if __name__ == "__main__":
    main()

