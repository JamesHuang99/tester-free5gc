#!/bin/bash
# Pre-flight checklist for UE registration testing

echo "========================================="
echo "  Pre-Flight Checklist"
echo "========================================="
echo

PASS=0
FAIL=0

check() {
    if [ $? -eq 0 ]; then
        echo "  ✅ $1"
        ((PASS++))
    else
        echo "  ❌ $1"
        ((FAIL++))
    fi
}

# 1. Check Docker
echo "1. Checking Docker..."
docker info &> /dev/null
check "Docker is running"

# 2. Check Python
echo
echo "2. Checking Python..."
python3 --version &> /dev/null
check "Python 3 is installed"

# 3. Check PyYAML
echo
echo "3. Checking Python dependencies..."
python3 -c "import yaml" 2>/dev/null
check "PyYAML is installed"

# 4. Check free5GC containers
echo
echo "4. Checking free5GC services..."

check_container() {
    docker ps | grep -q "$1" 2>/dev/null
    if [ $? -eq 0 ]; then
        echo "  ✅ $1 is running"
        ((PASS++))
    else
        echo "  ❌ $1 is NOT running"
        ((FAIL++))
    fi
}

check_container "mongodb"
check_container "nrf"
check_container "amf"
check_container "smf"
check_container "upf"
check_container "ueransim"

# 5. Check WebUI
echo
echo "5. Checking WebUI accessibility..."
response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5000 2>/dev/null)
if [ "$response" = "200" ] || [ "$response" = "301" ] || [ "$response" = "302" ]; then
    echo "  ✅ WebUI is accessible (HTTP $response)"
    ((PASS++))
else
    echo "  ❌ WebUI is NOT accessible (HTTP $response)"
    ((FAIL++))
fi

# 6. Check Docker networks
echo
echo "6. Checking Docker networks..."
docker network ls | grep -q "uunet" 2>/dev/null
check "uunet network exists"

docker network ls | grep -q "n2net" 2>/dev/null
check "n2net network exists"

# 7. Check /dev/net/tun
echo
echo "7. Checking TUN device..."
ls /dev/net/tun &> /dev/null
check "/dev/net/tun exists"

# 8. Check config template
echo
echo "8. Checking configuration files..."
[ -f "config/uecfg-template.yaml" ]
check "UE config template exists"

# 9. Check script files
echo
echo "9. Checking test scripts..."
[ -x "test_ue_registration.py" ]
check "Main test script is executable"

[ -x "cleanup.sh" ]
check "Cleanup script is executable"

# Summary
echo
echo "========================================="
echo "  Summary"
echo "========================================="
echo "  ✅ Passed: $PASS"
echo "  ❌ Failed: $FAIL"
echo

if [ $FAIL -eq 0 ]; then
    echo "🎉 All checks passed! Ready to start testing."
    echo
    echo "Run: ./quick_start.sh"
    exit 0
else
    echo "⚠️  Some checks failed. Please fix the issues above."
    echo
    echo "Common fixes:"
    echo "  - Start free5GC: docker-compose -f 411551011.yaml up -d"
    echo "  - Install PyYAML: pip3 install pyyaml"
    echo "  - Check Docker: sudo systemctl start docker"
    exit 1
fi
