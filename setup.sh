#!/bin/bash

# Premium Voice Assistant - Quick Setup Script
# Run this script to automatically set up the assistant

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                                                                ║"
echo "║        Premium Voice Assistant v2.0 - Setup Script            ║"
echo "║                                                                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Detect OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
    echo -e "${BLUE}🐧 Detected OS: Linux${NC}"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
    echo -e "${BLUE}🍎 Detected OS: macOS${NC}"
else
    OS="unknown"
    echo -e "${YELLOW}⚠️  Unknown OS. Manual setup may be required.${NC}"
fi

echo ""

# Check Python version
echo -e "${BLUE}🔍 Checking Python version...${NC}"
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    echo -e "${GREEN}✓ Python $PYTHON_VERSION found${NC}"
else
    echo -e "${RED}✗ Python 3 not found. Please install Python 3.8 or higher.${NC}"
    exit 1
fi

# Install system dependencies
echo ""
echo -e "${BLUE}📦 Installing system dependencies...${NC}"

if [ "$OS" == "linux" ]; then
    echo "This requires sudo privileges for system packages."
    read -p "Install system dependencies? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        sudo apt-get update
        sudo apt-get install -y portaudio19-dev python3-pyaudio espeak ffmpeg python3-dev
        echo -e "${GREEN}✓ System dependencies installed${NC}"
    else
        echo -e "${YELLOW}⚠️  Skipped system dependencies. You may need to install them manually.${NC}"
    fi
elif [ "$OS" == "macos" ]; then
    if command -v brew &> /dev/null; then
        echo "Installing via Homebrew..."
        brew install portaudio
        echo -e "${GREEN}✓ System dependencies installed${NC}"
    else
        echo -e "${YELLOW}⚠️  Homebrew not found. Please install: https://brew.sh/${NC}"
        echo -e "${YELLOW}   Then run: brew install portaudio${NC}"
    fi
fi

# Create virtual environment
echo ""
echo -e "${BLUE}🔧 Setting up virtual environment...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${YELLOW}⚠️  Virtual environment already exists${NC}"
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo ""
echo -e "${BLUE}📦 Upgrading pip...${NC}"
pip install --upgrade pip --quiet
echo -e "${GREEN}✓ pip upgraded${NC}"

# Install Python packages
echo ""
echo -e "${BLUE}📦 Installing Python packages...${NC}"
echo "This may take a few minutes..."

pip install --quiet python-dotenv numpy requests
pip install --quiet SpeechRecognition pyttsx3
pip install --quiet sounddevice soundfile scipy

# Try to install PyAudio
echo -e "${BLUE}📦 Installing PyAudio...${NC}"
if pip install --quiet pyaudio; then
    echo -e "${GREEN}✓ PyAudio installed${NC}"
else
    echo -e "${YELLOW}⚠️  PyAudio installation failed. Trying alternative method...${NC}"
    if [ "$OS" == "linux" ]; then
        sudo apt-get install -y python3-pyaudio
    fi
fi

# Install AI packages
echo -e "${BLUE}📦 Installing AI packages...${NC}"
pip install --quiet cerebras-cloud-sdk

# Optional packages
echo ""
echo -e "${BLUE}📦 Installing optional packages...${NC}"
pip install --quiet edge-tts gTTS 2>/dev/null || echo -e "${YELLOW}⚠️  Some optional packages failed to install${NC}"

# Create .env file if it doesn't exist
echo ""
echo -e "${BLUE}⚙️  Setting up configuration...${NC}"
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cat > .env << EOF
# API Keys for AI Services
CEREBRAS_API_KEY=your_cerebras_api_key_here
SARVAM_API_KEY=your_sarvam_api_key_here

# Optional Configuration
ASSISTANT_NAME=PremiumAssistant
DEFAULT_LANGUAGE=en
MAX_RESPONSE_LENGTH=500
EOF
    echo -e "${GREEN}✓ .env file created${NC}"
    echo -e "${YELLOW}⚠️  Please edit .env file and add your API keys!${NC}"
else
    echo -e "${YELLOW}⚠️  .env file already exists${NC}"
fi

# Create directories
mkdir -p logs
mkdir -p conversations

# Test installation
echo ""
echo -e "${BLUE}🧪 Testing installation...${NC}"

python3 << EOF
import sys
try:
    import speech_recognition as sr
    import pyttsx3
    import numpy as np
    print("✓ Core packages: OK")
    
    # Test microphone
    r = sr.Recognizer()
    mic = sr.Microphone()
    print("✓ Microphone: OK")
    
    # Test TTS
    engine = pyttsx3.init()
    print("✓ Text-to-Speech: OK")
    
    print("\n✅ All tests passed!")
    sys.exit(0)
except Exception as e:
    print(f"\n❌ Test failed: {e}")
    sys.exit(1)
EOF

TEST_RESULT=$?

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                    Setup Complete!                             ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

if [ $TEST_RESULT -eq 0 ]; then
    echo -e "${GREEN}✅ Installation successful!${NC}"
    echo ""
    echo -e "${BLUE}📋 Next steps:${NC}"
    echo "   1. Edit .env file and add your API keys:"
    echo "      nano .env"
    echo ""
    echo "   2. Activate virtual environment:"
    echo "      source venv/bin/activate"
    echo ""
    echo "   3. Run the assistant:"
    echo "      python premium_voice_assistant_v2.py"
    echo ""
    echo -e "${BLUE}📖 For more information, see SETUP_GUIDE.md${NC}"
else
    echo -e "${RED}❌ Installation completed with errors${NC}"
    echo ""
    echo -e "${YELLOW}Please check the error messages above and:${NC}"
    echo "   • Install missing system dependencies"
    echo "   • Check Python version (3.8+ required)"
    echo "   • Review SETUP_GUIDE.md for manual installation"
fi

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  Need help? Check SETUP_GUIDE.md for troubleshooting          ║"
echo "╚════════════════════════════════════════════════════════════════╝"