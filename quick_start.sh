#!/bin/bash
# Quick start script for UE registration testing

echo "========================================="
echo "  UE Registration Testing Quick Start"
echo "========================================="
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python3 is not installed"
    echo "Please install Python 3.7 or higher"
    exit 1
fi

echo "✅ Python3 found: $(python3 --version)"

# Check if PyYAML is installed
if ! python3 -c "import yaml" 2>/dev/null; then
    echo "📦 Installing required Python packages..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "❌ Failed to install dependencies"
        exit 1
    fi
    echo "✅ Dependencies installed"
else
    echo "✅ PyYAML already installed"
fi

# Check if Docker is running
if ! docker info &> /dev/null; then
    echo "❌ Error: Docker is not running"
    echo "Please start Docker and try again"
    exit 1
fi

echo "✅ Docker is running"

# Check if free5GC is running
if ! docker ps | grep -q "amf"; then
    echo "⚠️  Warning: AMF container not found"
    echo "Please make sure free5GC is running:"
    echo "  cd /path/to/free5gc"
    echo "  docker-compose -f 411551011.yaml up -d"
    read -p "Continue anyway? (y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "✅ free5GC AMF is running"
fi

# Check if WebUI is accessible
echo "🔍 Checking free5GC WebUI..."
if curl -s -o /dev/null -w "%{http_code}" http://localhost:5000 | grep -q "200\|301\|302"; then
    echo "✅ WebUI is accessible at http://localhost:5000"
else
    echo "⚠️  Warning: Cannot reach WebUI at http://localhost:5000"
    echo "Subscriber registration may fail"
fi

echo
echo "========================================="
echo "  Starting Test with 3 UEs"
echo "========================================="
echo

# Run the test
python3 test_ue_registration.py -n 3 -b 3

# Check exit status
if [ $? -eq 0 ]; then
    echo
    echo "========================================="
    echo "  ✅ Test Completed Successfully!"
    echo "========================================="
    echo
    echo "📊 Results saved in: results/"
    echo "📝 Logs saved in: logs/"
    echo
    echo "Next steps:"
    echo "  1. Review results: cat results/results_*.json | jq '.'"
    echo "  2. Scale up: python3 test_ue_registration.py -n 10 -b 5"
    echo "  3. Read README.md for more options"
else
    echo
    echo "========================================="
    echo "  ❌ Test Failed"
    echo "========================================="
    echo
    echo "Check logs in: logs/"
    echo "Review README.md for troubleshooting"
fi
