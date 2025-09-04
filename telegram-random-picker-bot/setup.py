#!/usr/bin/env python3
"""
Setup script for Telegram Random Picker Bot
This script helps you set up the bot quickly
"""

import os
import sys

def create_env_file():
    """Create .env file with user input"""
    if os.path.exists('.env'):
        print("✅ .env file already exists!")
        return
    
    print("🔧 Setting up your Telegram bot...")
    print("\nFirst, you need to create a bot with @BotFather on Telegram:")
    print("1. Message @BotFather")
    print("2. Send /newbot")
    print("3. Follow the instructions")
    print("4. Copy the bot token\n")
    
    token = input("Enter your bot token: ").strip()
    
    if not token:
        print("❌ No token provided. Exiting.")
        return
    
    with open('.env', 'w') as f:
        f.write(f"TELEGRAM_BOT_TOKEN={token}\n")
    
    print("✅ .env file created successfully!")

def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing dependencies...")
    os.system(f"{sys.executable} -m pip install -r requirements.txt")
    print("✅ Dependencies installed!")

def main():
    """Main setup function"""
    print("🎲 Telegram Random Picker Bot Setup")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not os.path.exists('requirements.txt'):
        print("❌ Please run this script from the bot directory!")
        return
    
    # Install dependencies
    install_dependencies()
    
    # Create .env file
    create_env_file()
    
    print("\n🚀 Setup complete!")
    print("\nNext steps:")
    print("1. Add your bot to a Telegram group")
    print("2. Run the bot: python advanced_bot.py")
    print("3. Try the /start command in your group")
    print("\nEnjoy your random picker bot! 🎉")

if __name__ == '__main__':
    main()
