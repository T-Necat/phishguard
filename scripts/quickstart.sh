#!/bin/bash

# PhishGuard Quick Start Script
# This script sets up and launches the PhishGuard application

set -e

echo "🛡️  PhishGuard Quick Start Script"
echo "=================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Step 1: Check Conda environment
echo "📦 Step 1: Checking Conda environment..."
if command -v conda &> /dev/null; then
    echo -e "${GREEN}✓${NC} Conda found"
    
    # Activate base environment if not already active
    if [[ "$CONDA_DEFAULT_ENV" != "base" ]]; then
        echo "Activating conda base environment..."
        eval "$(conda shell.bash hook)"
        conda activate base
    fi
    echo -e "${GREEN}✓${NC} Conda base environment active"
else
    echo -e "${RED}✗${NC} Conda not found. Please install Miniconda or Anaconda first."
    exit 1
fi
echo ""

# Step 2: Install dependencies
echo "📚 Step 2: Installing Python dependencies..."
if [ -f "requirements.txt" ]; then
    pip install -q -r requirements.txt
    echo -e "${GREEN}✓${NC} Dependencies installed"
else
    echo -e "${RED}✗${NC} requirements.txt not found"
    exit 1
fi
echo ""

# Step 2.5: Check .env file
echo "⚙️  Step 2.5: Checking configuration..."
if [ ! -f ".env" ] && [ -f "env.example" ]; then
    echo -e "${YELLOW}⚠${NC} .env file not found"
    read -p "Would you like to create it from env.example? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        cp env.example .env
        echo -e "${GREEN}✓${NC} .env file created"
        echo -e "${YELLOW}→${NC} Please edit .env file to configure your LM Studio settings"
        echo "  Default: LM_STUDIO_URL=http://localhost:12345/v1"
        echo "           LM_STUDIO_MODEL=qwen/qwen3-vl-30b"
    fi
elif [ -f ".env" ]; then
    echo -e "${GREEN}✓${NC} .env file found"
else
    echo -e "${YELLOW}⚠${NC} Using default configuration"
fi
echo ""

# Step 3: Check and download dataset
echo "📁 Step 3: Checking test dataset..."
DATASET_DIR="datasets/phishguard_test_100"
if [ -d "$DATASET_DIR" ] && [ -f "$DATASET_DIR/ground_truth.csv" ]; then
    echo -e "${GREEN}✓${NC} Test dataset already exists"
else
    echo "Downloading test dataset..."
    python datasets/download_dataset.py
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓${NC} Test dataset downloaded"
    else
        echo -e "${YELLOW}⚠${NC} Dataset download failed (optional, continuing...)"
    fi
fi
echo ""

# Step 4: Check LM Studio connection
echo "🔌 Step 4: Checking LM Studio connection..."
if curl -s --max-time 5 http://localhost:12345 > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC} LM Studio is running"
else
    echo -e "${RED}✗${NC} Cannot connect to LM Studio at http://localhost:12345"
    echo ""
    echo "Please ensure:"
    echo "  1. LM Studio is installed and running"
    echo "  2. API server is started (CMD+R or Server tab)"
    echo "  3. Qwen3-VL-30B-A3B-Instruct model is loaded"
    echo "  4. Server is running on port 12345"
    echo ""
    read -p "Do you want to continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi
echo ""

# Step 5: Launch Streamlit
echo "🚀 Step 5: Launching PhishGuard application..."
echo ""
echo "=================================="
echo "PhishGuard is starting..."
echo "The application will open in your browser"
echo "Press Ctrl+C to stop the application"
echo "=================================="
echo ""

streamlit run src/app.py

# Note: Script will wait here until Streamlit is stopped
echo ""
echo "👋 PhishGuard stopped. Goodbye!"

