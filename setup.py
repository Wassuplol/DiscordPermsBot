#!/usr/bin/env python3
"""
Setup script for Discord Permission Management Bot
This script helps set up the bot environment and install dependencies.
"""

import os
import sys
import subprocess


def install_dependencies():
    """Install required Python packages."""
    print("Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"✗ Error installing dependencies: {e}")
        sys.exit(1)


def create_env_file():
    """Create a .env file template if it doesn't exist."""
    if os.path.exists(".env"):
        print("✓ .env file already exists")
        return
    
    print("Creating .env file template...")
    with open(".env", "w") as f:
        f.write("# Discord Bot Token - Keep this secure!\n")
        f.write("DISCORD_TOKEN=your_discord_bot_token_here\n")
    
    print("✓ .env file created! Remember to add your bot token.")


def main():
    """Main setup function."""
    print("Discord Permission Management Bot - Setup")
    print("=" * 50)
    
    # Install dependencies
    install_dependencies()
    
    # Create .env file
    create_env_file()
    
    print("\nSetup complete!")
    print("To run the bot:")
    print("1. Add your bot token to the .env file")
    print("2. Run: python permission_bot.py")


if __name__ == "__main__":
    main()