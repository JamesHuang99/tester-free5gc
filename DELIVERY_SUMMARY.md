# UE Registration Testing Framework - Delivery Summary

## 📦 What's Included

I've created a complete, production-ready testing framework for measuring UE registration times in your free5GC + UERANSIM environment.

### Core Components

1. **test_ue_registration.py** (500+ lines)
   - Main testing script with 4 classes
   - Fully automated workflow
   - Thread-based parallel execution
   - Detailed logging and error handling

2. **Configuration Management**
   - Template-based UE config generation
   - Automatic unique IMSI/IMEI assignment
   - Easy customization

3. **Subscriber Management**
   - Automated registration via WebUI API
   - Batch processing support
   - Complete 5G subscription data

4. **Container Orchestration**
   - Docker-based UE launching
   - Real-time log monitoring
   - Accurate time measurement

5. **Results Analysis**
   - JSON-formatted results
   - Statistical analysis (avg, min, max)
   - Success rate tracking

### Helper Scripts

- **quick_start.sh** - One-command testing
- **preflight_check.sh** - System verification
- **cleanup.sh** - Easy cleanup
- **progressive_test.sh** - Gradual scaling (3→1000 UEs)

### Documentation

- **QUICKSTART.md** - Get started in 5 minutes
- **README.md** - Complete documentation (300+ lines)
- **ARCHITECTURE.md** - System design and diagrams

## 🎯 Key Features

✅ **Start Small, Scale Big**
   - Begin with 3 UEs to verify setup
   - Scale to 1000+ UEs when ready

✅ **Fully Automated**
   - Config generation
   - Subscriber registration
   - Container launching
   - Time measurement
   - Results reporting

✅ **Robust & Reliable**
   - Error handling
   - Retry logic
   - Timeout protection
   - Cleanup on failure

✅ **Production Quality**
   - Comprehensive logging
   - Thread-safe execution
   - Resource management
   - Detailed reporting

## 🚀 How to Use

### Step 1: Prepare Your Environment
```bash
# Make sure free5GC is running
docker-compose -f 411551011.yaml up -d

# Extract the framework
cd ue-testing

# Verify setup
./preflight_check.sh
```

### Step 2: Run Your First Test (3 UEs)
```bash
./quick_start.sh
```

### Step 3: Review Results
```bash
cat results/results_*.json
```

### Step 4: Scale Up
```bash
# 10 UEs
python3 test_ue_registration.py -n 10 -b 5

# 50 UEs
python3 test_ue_registration.py -n 50 -b 10

# 100 UEs
python3 test_ue_registration.py -n 100 -b 20
```

## 📊 Expected Results (3 UEs)

For a healthy setup, you should see:

```
==========================================================
TEST RESULTS SUMMARY
==========================================================
Total UEs:              3
Successful:             3
Failed:                 0
Success Rate:           100.00%
Avg Registration Time:  2.456s
Min Registration Time:  2.123s
Max Registration Time:  2.789s
==========================================================
```

## 🔧 Customization Points

### Change Base IMSI
Edit in `test_ue_registration.py`:
```python
class UEConfig:
    def __init__(self, base_imsi: str = "208930000000000"):
        self.base_imsi = "YOUR_BASE_IMSI"  # Change here
```

### Modify UE Configuration
Edit `config/uecfg-template.yaml`:
```yaml
mcc: '208'  # Change to your MCC
mnc: '93'   # Change to your MNC
key: '8baf473f2f8fd09487cccbd7097c6862'  # Your K value
```

### Adjust Timing
In `test_ue_registration.py`:
```python
max_wait = 30  # Seconds to wait for registration
check_interval = 0.5  # How often to check logs
```

## 📈 Scaling Guidelines

| UEs  | Batch Size | Est. Time | Memory  |
|------|------------|-----------|---------|
| 3    | 3          | ~15 sec   | ~500MB  |
| 10   | 5          | ~45 sec   | ~1.5GB  |
| 50   | 10         | ~3 min    | ~6GB    |
| 100  | 20         | ~8 min    | ~12GB   |
| 500  | 50         | ~30 min   | ~50GB   |
| 1000 | 50         | ~60 min   | ~100GB  |

## 🛠️ Troubleshooting

### Common Issues

1. **"Network not found"**
   ```bash
   # Check network name
   docker network ls | grep uu
   
   # Use correct name
   python3 test_ue_registration.py --network YOUR_NETWORK_NAME
   ```

2. **UEs not registering**
   ```bash
   # Check AMF
   docker logs amf | tail -50
   
   # Check UE
   docker logs ue_test_1
   ```

3. **WebUI not accessible**
   ```bash
   # Verify WebUI is running
   docker ps | grep webui
   curl http://localhost:5000
   ```

## 🎓 Recommended Testing Flow

### Day 1: Verification
- Run preflight check
- Test with 3 UEs
- Verify 100% success rate
- Understand the results

### Day 2: Small Scale
- Test with 10 UEs
- Test with 50 UEs
- Monitor system resources
- Check for any issues

### Day 3: Medium Scale
- Test with 100 UEs
- Optimize batch sizes
- Check database performance
- Monitor network load

### Day 4+: Large Scale
- Test with 500 UEs
- Test with 1000 UEs
- Identify bottlenecks
- Optimize configurations

## 📚 Files Overview

```
ue-testing/
├── test_ue_registration.py    # Main script (start here for code)
├── quick_start.sh              # Quick test (start here for testing)
├── preflight_check.sh          # System check (run first!)
├── cleanup.sh                  # Cleanup utility
├── progressive_test.sh         # Gradual scaling
├── requirements.txt            # Python deps
├── QUICKSTART.md              # 5-min guide (read first!)
├── README.md                   # Full docs (reference)
├── ARCHITECTURE.md             # Design docs (for understanding)
└── config/
    └── uecfg-template.yaml     # UE config template
```

## 💡 Pro Tips

1. **Always start with preflight check**
2. **Begin with 3 UEs to verify setup**
3. **Monitor docker stats during tests**
4. **Check logs for any warnings**
5. **Scale gradually, don't jump to 1000**
6. **Keep successful configs for future tests**

## 🎯 Success Criteria

Your testing is successful when:
- ✅ Preflight check passes all tests
- ✅ 3 UEs register with 100% success
- ✅ Registration time < 5 seconds
- ✅ No errors in logs
- ✅ Containers run stably

## 🚦 Next Steps

1. **Extract the framework**: Download ue-testing folder
2. **Run preflight check**: `./preflight_check.sh`
3. **Do first test**: `./quick_start.sh`
4. **Review results**: Check results/ and logs/
5. **Scale up**: Use progressive_test.sh or run manually
6. **Customize**: Modify configs as needed

## 📞 Support Resources

- **Quick questions**: Check QUICKSTART.md
- **Detailed info**: Check README.md
- **Architecture**: Check ARCHITECTURE.md
- **free5GC issues**: https://github.com/free5gc/free5gc
- **UERANSIM issues**: https://github.com/aligungr/UERANSIM

---

## 🎉 You're Ready!

The framework is complete and ready to use. Start with:

```bash
cd ue-testing
./preflight_check.sh
./quick_start.sh
```

Good luck with your UE registration testing! 🚀
