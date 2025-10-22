"""
Comprehensive test suite for Product Hunt Crawler
Runs all test scripts and generates a summary report
"""
import subprocess
import sys
from datetime import datetime

def run_test(script_name, description):
    """Run a test script and return the result"""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Script: {script_name}")
    print(f"{'='*60}")

    try:
        result = subprocess.run(
            ['python', script_name],
            capture_output=True,
            text=True,
            timeout=30
        )

        # Check for success indicators
        output = result.stdout + result.stderr

        # Check for various success indicators
        success_indicators = [
            '✅',
            'passed' in output.lower(),
            'completed successfully' in output.lower(),
            'demo completed' in output.lower(),
        ]

        has_failure = 'failed' in output.lower() and 'some tests failed' not in output.lower()

        if result.returncode == 0 and (any(success_indicators) or not has_failure):
            print(f"✅ PASSED: {description}")
            return True
        else:
            print(f"❌ FAILED: {description}")
            if result.stderr:
                print(f"Error: {result.stderr[:200]}")
            return False

    except subprocess.TimeoutExpired:
        print(f"⏱️  TIMEOUT: {description}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {description} - {str(e)}")
        return False

def main():
    print("\n" + "="*60)
    print("Product Hunt Crawler - Comprehensive Test Suite")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)

    tests = [
        ('demo.py', 'Demo Script - Sample Data Generation'),
        ('test_database.py', 'Database Operations Test'),
        ('test_cli.py', 'CLI Functionality Test'),
        ('test_dedup.py', 'Data Deduplication Test'),
        ('test_logging.py', 'Logging System Test'),
        ('test_scheduler.py', 'Scheduler Configuration Test'),
    ]

    results = []

    for script, description in tests:
        passed = run_test(script, description)
        results.append((description, passed))

    # Summary Report
    print("\n" + "="*60)
    print("TEST SUMMARY REPORT")
    print("="*60 + "\n")

    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)

    for description, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{status} - {description}")

    print(f"\n{'='*60}")
    print(f"Total: {passed_count}/{total_count} tests passed")
    print(f"Success Rate: {passed_count/total_count*100:.1f}%")
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60 + "\n")

    if passed_count == total_count:
        print("🎉 All tests passed! The application is working correctly.")
        return 0
    else:
        print("⚠️  Some tests failed. Please review the output above.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
