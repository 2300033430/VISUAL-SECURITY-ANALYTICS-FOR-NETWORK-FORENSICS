"""
Setup script for Network Forensics Visualization.
"""
import os
import subprocess
import sys

def check_python_version():
    """Check if Python version is 3.8+."""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required.")
        sys.exit(1)
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def install_dependencies():
    """Install Python dependencies."""
    print("\nInstalling Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully")
    except subprocess.CalledProcessError:
        print("✗ Failed to install dependencies")
        sys.exit(1)

def setup_env_file():
    """Create .env file from .env.example if it doesn't exist."""
    if not os.path.exists(".env"):
        if os.path.exists(".env.example"):
            import shutil
            shutil.copy(".env.example", ".env")
            print("✓ Created .env file from .env.example")
            print("  Please update .env with your Neo4j credentials")
        else:
            print("⚠ .env.example not found")
    else:
        print("✓ .env file already exists")

def main():
    """Main setup function."""
    print("=" * 50)
    print("Network Forensics Visualization - Setup")
    print("=" * 50)
    
    check_python_version()
    install_dependencies()
    setup_env_file()
    
    print("\n" + "=" * 50)
    print("Setup complete!")
    print("=" * 50)
    print("\nNext steps:")
    print("1. Install Neo4j from https://neo4j.com/download/")
    print("2. Update .env with your Neo4j credentials")
    print("3. Run: python backend/init_db.py")
    print("4. Run: python backend/load_sample_data.py")
    print("5. Run: python backend/app.py")
    print("6. Open frontend/index.html in a web browser")

if __name__ == "__main__":
    main()
