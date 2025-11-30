#!/usr/bin/env python3
"""
UE Registration Time Testing Script for free5GC (Version 5 - Final Timing Fix)
Enhanced with configurable inter-UE launch delay for fine-tuning

Fixed in v5:
- Registration time now captured BEFORE docker logs command execution
- This prevents docker logs overhead (1-3s) from inflating the measurement
- Combined with v4 fix: timer starts after container is running
- Result: Accurate registration time measurement within the 30s timeout window

Fixed in v4:
- Registration timer starts AFTER docker container is confirmed running
- This prevents docker launch overhead from inflating registration time measurements

Modified features:
- Sequential mode launches UEs at fixed intervals regardless of registration status
- UEs are launched asynchronously and monitored in parallel
- Better control for realistic testing scenarios
"""

import os
import sys
import time
import json
import subprocess
import logging
import argparse
import threading
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed

# Configuration
SCRIPT_DIR = Path(__file__).parent.absolute()
CONFIG_DIR = SCRIPT_DIR / "config"
RESULTS_DIR = SCRIPT_DIR / "results"
LOGS_DIR = SCRIPT_DIR / "logs"

# Create directories if they don't exist
CONFIG_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOGS_DIR / f'test_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class UEConfig:
    """Generate and manage UE configurations"""
    
    def __init__(self, base_imsi: str = "208930000000000"):
        self.base_imsi = base_imsi
        self.base_imei = "356938035643800"
        self.base_imeisv = "4370816125816151"
        
    def generate_configs(self, num_ues: int, template_path: Path, output_dir: Path):
        """Generate configuration files for multiple UEs"""
        logger.info(f"Generating {num_ues} UE configuration files...")
        
        # Read template
        with open(template_path, 'r') as f:
            template = f.read()
        
        configs = []
        for i in range(1, num_ues + 1):
            # Generate unique identifiers
            supi = f"imsi-{int(self.base_imsi) + i}"
            imei = str(int(self.base_imei) + i)
            imeisv = str(int(self.base_imeisv) + i)
            
            # Replace placeholders
            config_content = template.replace('SUPI_PLACEHOLDER', supi)
            config_content = config_content.replace('IMEI_PLACEHOLDER', imei)
            config_content = config_content.replace('IMEISV_PLACEHOLDER', imeisv)
            
            # Write config file
            config_file = output_dir / f"uecfg_{i}.yaml"
            with open(config_file, 'w') as f:
                f.write(config_content)
            
            configs.append({
                'id': i,
                'supi': supi,
                'imei': imei,
                'config_file': config_file
            })
            
        logger.info(f"Generated {len(configs)} configuration files")
        return configs


class UELauncher:
    """Launch and manage UE containers with configurable delays"""
    
    def __init__(self, network_name: str = "lab2_uunet", inter_ue_delay: float = 0.0, program_start_time: float = None):
        self.network_name = network_name
        self.inter_ue_delay = inter_ue_delay  # Delay between individual UE launches
        self.program_start_time = program_start_time or time.time()  # Reference time
        self.ue_containers = []
        self.launch_lock = threading.Lock()  # Thread-safe container list management
        
    def launch_ue(self, ue_id: int, config_file: Path, supi: str) -> Tuple[int, float, bool, float]:
        """Launch a single UE container and measure registration time"""
        container_name = f"ue_test_{ue_id}"
        
        try:
            # Remove existing container if exists
            subprocess.run(['docker', 'rm', '-f', container_name], 
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            # Record launch initiation time (for tracking when launch was requested)
            launch_initiation_time = time.time()
            launch_time_from_program_start = launch_initiation_time - self.program_start_time
            
            # Launch UE container
            cmd = [
                'docker', 'run', '-d',
                '--name', container_name,
                '--network', self.network_name,
                '--cap-add', 'NET_ADMIN',
                '--device', '/dev/net/tun',
                '-v', f'{config_file.absolute()}:/ueransim/config/uecfg.yaml',
                'free5gc/ueransim:latest',
                './nr-ue', '-c', './config/uecfg.yaml'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode != 0:
                logger.error(f"Failed to launch UE {ue_id}: {result.stderr}")
                return ue_id, 0.0, False, launch_time_from_program_start
            
            # FIXED: Start registration timer AFTER container is confirmed running
            # Wait a brief moment for container to fully start
            time.sleep(0.1)
            
            # Verify container is running
            check_cmd = ['docker', 'inspect', '-f', '{{.State.Running}}', container_name]
            check_result = subprocess.run(check_cmd, capture_output=True, text=True)
            
            if 'true' not in check_result.stdout:
                logger.error(f"UE {ue_id} container failed to start properly")
                return ue_id, 0.0, False, launch_time_from_program_start
            
            # NOW start the registration timer (after container is confirmed running)
            start_time = time.time()
            
            with self.launch_lock:
                self.ue_containers.append(container_name)
            logger.info(f"UE {ue_id} container started at T+{launch_time_from_program_start:.3f}s")
            
            # Wait for registration and check logs
            max_wait = 30  # seconds
            check_interval = 0.5
            elapsed = 0
            registered = False
            
            while elapsed < max_wait:
                time.sleep(check_interval)
                elapsed += check_interval
                
                # Record the time BEFORE checking logs (to avoid docker logs overhead)
                check_time = time.time()
                
                # Check container logs for registration success
                log_cmd = ['docker', 'logs', container_name]
                log_result = subprocess.run(log_cmd, capture_output=True, text=True)
                
                if 'Registration is successful' in log_result.stdout or \
                   'PDU Session establishment is successful' in log_result.stdout:
                    # Use check_time (before docker logs) for accurate measurement
                    registration_time = check_time - start_time
                    logger.info(f"✅ UE {ue_id} ({supi}) registered in {registration_time:.3f}s (started at T+{launch_time_from_program_start:.3f}s)")
                    registered = True
                    break
                
                # Check if container is still running
                check_cmd = ['docker', 'inspect', '-f', '{{.State.Running}}', container_name]
                check_result = subprocess.run(check_cmd, capture_output=True, text=True)
                if 'false' in check_result.stdout:
                    logger.error(f"❌ UE {ue_id} container stopped unexpectedly")
                    break
            
            if not registered:
                logger.warning(f"⚠️  UE {ue_id} ({supi}) did not register within {max_wait}s")
                registration_time = 0.0
            
            return ue_id, registration_time, registered, launch_time_from_program_start
            
        except Exception as e:
            logger.error(f"Error launching UE {ue_id}: {e}")
            return ue_id, 0.0, False, 0.0
    
    def launch_sequential_fixed_interval(self, ue_configs: List[Dict], inter_ue_delay: float = 0.0) -> List[Dict]:
        """
        Launch UEs at fixed intervals regardless of registration status.
        Each UE is launched asynchronously and monitored in parallel.
        """
        logger.info(f"Launching {len(ue_configs)} UEs sequentially with fixed {inter_ue_delay}s interval...")
        logger.info("Note: UEs will be launched at fixed intervals regardless of registration status")
        
        # Use ThreadPoolExecutor to handle UE monitoring asynchronously
        futures = []
        results = []
        
        with ThreadPoolExecutor(max_workers=len(ue_configs)) as executor:
            for i, ue in enumerate(ue_configs):
                # Calculate when this UE should be launched
                scheduled_launch_time = i * inter_ue_delay if i > 0 else 0
                
                logger.info(f"Scheduling UE {i+1}/{len(ue_configs)} to launch at T+{scheduled_launch_time:.3f}s...")
                
                # Sleep until it's time to launch this UE
                if i > 0 and inter_ue_delay > 0:
                    time.sleep(inter_ue_delay)
                
                # Launch UE asynchronously (submit to thread pool)
                future = executor.submit(
                    self.launch_ue, 
                    ue['id'], 
                    ue['config_file'], 
                    ue['supi']
                )
                futures.append(future)
                
                logger.info(f"UE {i+1}/{len(ue_configs)} launch initiated")
            
            # Wait for all UEs to complete their registration attempts
            logger.info("All UEs launched. Waiting for registration attempts to complete...")
            for future in as_completed(futures):
                ue_id, reg_time, success, launch_start_time = future.result()
                results.append({
                    'ue_id': ue_id,
                    'registration_time': reg_time,
                    'success': success,
                    'launch_time_offset': launch_start_time
                })
        
        # Sort results by UE ID for consistent reporting
        results.sort(key=lambda x: x['ue_id'])
        
        return results
    
    def launch_batch(self, ue_configs: List[Dict], batch_size: int, 
                    delay_between_batches: float = 2.0, inter_ue_delay: float = 0.0) -> List[Dict]:
        """
        Launch UEs in batches at fixed intervals.
        Batches are launched at fixed intervals regardless of previous batch completion.
        All UEs are monitored asynchronously until they complete or timeout.
        """
        logger.info(f"Launching {len(ue_configs)} UEs in batches of {batch_size}...")
        logger.info(f"Inter-UE delay: {inter_ue_delay}s, Batch delay: {delay_between_batches}s")
        logger.info("Note: Batches will launch at fixed intervals regardless of previous batch status")
        
        batches = [ue_configs[i:i + batch_size] for i in range(0, len(ue_configs), batch_size)]
        
        # Use a single ThreadPoolExecutor for all UEs across all batches
        all_futures = []
        
        with ThreadPoolExecutor(max_workers=len(ue_configs)) as executor:
            for batch_num, batch in enumerate(batches, 1):
                logger.info(f"Launching batch {batch_num}/{len(batches)} ({len(batch)} UEs)...")
                
                # Launch all UEs in this batch
                for idx, ue in enumerate(batch):
                    # If inter-UE delay is set, stagger launches within the batch
                    if inter_ue_delay > 0 and idx > 0:
                        time.sleep(inter_ue_delay)
                    
                    # Launch UE asynchronously
                    future = executor.submit(
                        self.launch_ue, 
                        ue['id'], 
                        ue['config_file'], 
                        ue['supi']
                    )
                    all_futures.append((future, ue))
                    logger.info(f"UE {ue['id']} from batch {batch_num} launched")
                
                logger.info(f"Batch {batch_num} launch initiated (monitoring continues in background)")
                
                # Wait before next batch (except for the last batch)
                if batch_num < len(batches) and delay_between_batches > 0:
                    logger.info(f"Waiting {delay_between_batches}s before next batch...")
                    time.sleep(delay_between_batches)
            
            # Now wait for all UEs across all batches to complete
            logger.info("All batches launched. Waiting for all UE registration attempts to complete...")
            results = []
            
            for future, ue in all_futures:
                ue_id, reg_time, success, launch_start_time = future.result()
                results.append({
                    'ue_id': ue_id,
                    'supi': ue['supi'],
                    'registration_time': reg_time,
                    'success': success,
                    'launch_time_offset': launch_start_time
                })
        
        # Sort results by UE ID for consistent reporting
        results.sort(key=lambda x: x['ue_id'])
        
        return results
    
    def cleanup(self):
        """Clean up all UE containers"""
        logger.info(f"Cleaning up {len(self.ue_containers)} UE containers...")
        
        for container in self.ue_containers:
            try:
                subprocess.run(['docker', 'rm', '-f', container], 
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception as e:
                logger.warning(f"Failed to remove container {container}: {e}")
        
        self.ue_containers.clear()
        logger.info("Cleanup completed")


class ResultsAnalyzer:
    """Analyze and report test results"""
    
    @staticmethod
    def analyze_results(results: List[Dict], output_file: Path, test_params: dict = None):
        """Analyze and save test results"""
        
        successful = [r for r in results if r['success']]
        failed = [r for r in results if not r['success']]
        
        if successful:
            reg_times = [r['registration_time'] for r in successful]
            avg_time = sum(reg_times) / len(reg_times)
            min_time = min(reg_times)
            max_time = max(reg_times)
        else:
            avg_time = min_time = max_time = 0.0
        
        summary = {
            'test_parameters': test_params or {},
            'total_ues': len(results),
            'successful': len(successful),
            'failed': len(failed),
            'success_rate': len(successful) / len(results) * 100 if results else 0,
            'avg_registration_time': avg_time,
            'min_registration_time': min_time,
            'max_registration_time': max_time,
            'detailed_results': results
        }
        
        # Save results
        with open(output_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        # Print summary
        logger.info("=" * 60)
        logger.info("TEST RESULTS SUMMARY")
        logger.info("=" * 60)
        if test_params:
            logger.info(f"Test Parameters:")
            for key, value in test_params.items():
                logger.info(f"  {key}: {value}")
            logger.info("-" * 60)
        logger.info(f"Total UEs:              {summary['total_ues']}")
        logger.info(f"Successful:             {summary['successful']}")
        logger.info(f"Failed:                 {summary['failed']}")
        logger.info(f"Success Rate:           {summary['success_rate']:.2f}%")
        logger.info(f"Avg Registration Time:  {summary['avg_registration_time']:.3f}s")
        logger.info(f"Min Registration Time:  {summary['min_registration_time']:.3f}s")
        logger.info(f"Max Registration Time:  {summary['max_registration_time']:.3f}s")
        logger.info("=" * 60)
        logger.info(f"Detailed results saved to: {output_file}")
        
        return summary


def main():
    parser = argparse.ArgumentParser(
        description='UE Registration Time Testing for free5GC (v5 - Final Timing Fix)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test 3 UEs with default settings
  %(prog)s -n 3
  
  # Test 10 UEs sequentially with 1 second fixed interval between launches
  %(prog)s -n 10 --sequential --inter-ue-delay 1.0
  
  # Test 50 UEs in batches of 10, with 0.5s between UEs and 5s between batches
  %(prog)s -n 50 -b 10 --inter-ue-delay 0.5 --batch-delay 5.0
  
  # Sequential launch with 2s fixed interval (launches happen every 2s regardless of status)
  %(prog)s -n 10 --sequential --inter-ue-delay 2.0
        """)
    
    parser.add_argument('-n', '--num-ues', type=int, default=3,
                       help='Number of UEs to test (default: 3)')
    parser.add_argument('-b', '--batch-size', type=int, default=3,
                       help='Number of UEs to launch simultaneously (default: 3)')
    parser.add_argument('--inter-ue-delay', type=float, default=0.0,
                       help='Delay in seconds between launching individual UEs (default: 0.0)')
    parser.add_argument('--batch-delay', type=float, default=2.0,
                       help='Delay in seconds between batches (default: 2.0)')
    parser.add_argument('--sequential', action='store_true',
                       help='Launch UEs at fixed intervals (asynchronously) instead of in batches')
    parser.add_argument('--skip-cleanup', action='store_true',
                       help='Skip cleanup after test (keep containers running)')
    parser.add_argument('--network', type=str, default='lab2_uunet',
                       help='Docker network name (default: lab2_uunet)')
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.inter_ue_delay < 0:
        logger.error("Inter-UE delay must be >= 0")
        sys.exit(1)
    
    if args.batch_delay < 0:
        logger.error("Batch delay must be >= 0")
        sys.exit(1)
    
    # Record program start time for absolute timestamps
    program_start_time = time.time()
    
    logger.info("=" * 60)
    logger.info("Starting UE Registration Time Test (v5 - Final Timing Fix - free5GC)")
    logger.info("=" * 60)
    logger.info(f"Number of UEs:         {args.num_ues}")
    if args.sequential:
        logger.info(f"Launch mode:           Sequential (Fixed Interval)")
        logger.info(f"Inter-UE delay:        {args.inter_ue_delay}s")
        logger.info(f"Note: UEs launch every {args.inter_ue_delay}s regardless of status")
    else:
        logger.info(f"Launch mode:           Batch (Fixed Interval)")
        logger.info(f"Batch size:            {args.batch_size}")
        logger.info(f"Inter-UE delay:        {args.inter_ue_delay}s")
        logger.info(f"Batch delay:           {args.batch_delay}s")
        logger.info(f"Note: Batches launch every {args.batch_delay}s regardless of status")
    logger.info(f"Network:               {args.network}")
    logger.info("=" * 60)
    
    try:
        # Step 1: Generate UE configurations
        ue_config = UEConfig()
        template_path = CONFIG_DIR / "uecfg-template.yaml"
        
        if not template_path.exists():
            logger.error(f"Template file not found: {template_path}")
            sys.exit(1)
        
        ue_configs = ue_config.generate_configs(args.num_ues, template_path, CONFIG_DIR)
        
        # Step 2: Launch UEs and measure registration time
        launcher = UELauncher(args.network, args.inter_ue_delay, program_start_time)
        
        if args.sequential:
            # Sequential launch with fixed intervals
            test_results = launcher.launch_sequential_fixed_interval(ue_configs, args.inter_ue_delay)
        else:
            # Batch launch
            test_results = launcher.launch_batch(
                ue_configs, 
                args.batch_size, 
                args.batch_delay,
                args.inter_ue_delay
            )
        
        # Step 3: Analyze results
        test_params = {
            'num_ues': args.num_ues,
            'launch_mode': 'sequential_fixed_interval' if args.sequential else 'batch_fixed_interval',
            'batch_size': args.batch_size if not args.sequential else 'N/A',
            'inter_ue_delay': args.inter_ue_delay,
            'batch_delay': args.batch_delay if not args.sequential else 'N/A',
            'network': args.network
        }
        
        results_file = RESULTS_DIR / f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        ResultsAnalyzer.analyze_results(test_results, results_file, test_params)
        
        # Step 4: Cleanup
        if not args.skip_cleanup:
            logger.info("Cleaning up in 5 seconds... (Press Ctrl+C to cancel)")
            time.sleep(5)
            launcher.cleanup()
        else:
            logger.info("Skipping cleanup - containers left running for inspection")
        
        logger.info("Test completed successfully!")
        
    except KeyboardInterrupt:
        logger.info("\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Test failed with error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
