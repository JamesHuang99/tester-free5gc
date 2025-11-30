#!/bin/bash
# Cleanup script for UE registration testing

echo "=== UE Testing Cleanup Script ==="
echo

# Stop and remove all test UE containers
echo "Stopping and removing UE test containers..."
docker ps -a | grep "ue_test_" | awk '{print $1}' | xargs -r docker rm -f

# Optional: Remove generated config files
read -p "Do you want to remove generated UE config files? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Removing generated config files..."
    rm -f ./config/uecfg_*.yaml
    echo "Config files removed"
else
    echo "Keeping config files"
fi

echo
echo "Cleanup completed!"
