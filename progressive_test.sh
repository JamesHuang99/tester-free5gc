#!/bin/bash
# Progressive scaling test - from 3 to 1000 UEs
# This script helps you scale your tests incrementally

echo "========================================="
echo "  Progressive Scaling Test"
echo "========================================="
echo

# Test configurations: [num_ues, batch_size]
declare -a tests=(
    "3 3"
    "10 5"
    "50 10"
    "100 20"
    "500 50"
    "1000 50"
)

for test in "${tests[@]}"; do
    read -ra params <<< "$test"
    num_ues=${params[0]}
    batch_size=${params[1]}
    
    echo
    echo "========================================="
    echo "  Testing with $num_ues UEs (batch: $batch_size)"
    echo "========================================="
    
    read -p "Proceed with $num_ues UEs? (y/n/q to quit): " -n 1 -r
    echo
    
    if [[ $REPLY =~ ^[Qq]$ ]]; then
        echo "Exiting..."
        exit 0
    fi
    
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Skipping $num_ues UEs test"
        continue
    fi
    
    # Run test
    python3 test_ue_registration.py -n $num_ues -b $batch_size
    
    if [ $? -ne 0 ]; then
        echo "❌ Test failed at $num_ues UEs"
        read -p "Continue with next test? (y/n): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    else
        echo "✅ Test passed for $num_ues UEs"
    fi
    
    # Wait between tests
    if [ $num_ues -lt 1000 ]; then
        echo "Waiting 10 seconds before next test..."
        sleep 10
    fi
done

echo
echo "========================================="
echo "  All Tests Completed!"
echo "========================================="
echo "Check results/ directory for detailed reports"
