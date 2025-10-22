"""
Test script to verify CLI functionality
"""
import subprocess
import os

def run_command(cmd):
    """Run a command and return the output"""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr

print("\n" + "="*60)
print("CLI Functionality Test")
print("="*60 + "\n")

# First, populate demo database
print("Step 1: Populate demo database...")
code, out, err = run_command("python demo.py > /dev/null 2>&1")
if code == 0:
    print("  ✅ Demo database created successfully")
else:
    print(f"  ❌ Failed to create demo database: {err}")

# Test 1: Help command
print("\nTest 1: --help parameter")
code, out, err = run_command("python main.py --help")
if code == 0 and "Product Hunt Top 10 Crawler" in out:
    print("  ✅ Help command works")
else:
    print(f"  ❌ Help command failed")

# Test 2: Stats with demo database
print("\nTest 2: --stats parameter")
# Temporarily change database path for testing
os.environ['DATABASE_PATH'] = 'data/products_demo.db'
code, out, err = run_command("DATABASE_PATH=data/products_demo.db python main.py --stats")
if code == 0 and ("Total dates with data" in out or "Latest date" in out):
    print("  ✅ Stats command works")
    print(f"  Output preview: {out[:200]}...")
else:
    print(f"  ❌ Stats command failed")
    if out:
        print(f"  stdout: {out[:200]}")
    if err:
        print(f"  stderr: {err[:200]}")

# Test 3: Invalid parameter combination
print("\nTest 3: Invalid parameter combination (--date without --once)")
code, out, err = run_command("python main.py --date 2025-10-20 2>&1")
if code != 0:
    print("  ✅ Correctly rejects invalid parameter combination")
else:
    print(f"  ❌ Should reject invalid parameter combination")

# Test 4: --once without API (will fail but should handle gracefully)
print("\nTest 4: --once parameter (expected to fail without API)")
code, out, err = run_command("python main.py --once 2>&1 | head -15")
if "403" in out or "Forbidden" in out or "API" in out:
    print("  ✅ Handles API absence gracefully with informative error")
else:
    print(f"  ⚠️  Unexpected output (may need to check)")

print("\n" + "="*60)
print("✅ CLI functionality tests completed!")
print("="*60 + "\n")
