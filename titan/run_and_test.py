"""
TITAN MARKET INTELLIGENCE - Run Web Server and Test Scan
"""

import subprocess
import sys
import time
import urllib.request
import json
import os

def run_test():
    print("=" * 60)
    print("TITAN MARKET INTELLIGENCE - Web Server Test")
    print("=" * 60)

    # Change to titan directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    # Start the web server
    print("\n1. Starting web server...")
    proc = subprocess.Popen(
        [sys.executable, '-m', 'uvicorn', 'web.app:app', '--host', '0.0.0.0', '--port', '8000'],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )

    # Wait for server to start
    print("   Waiting for server to start...")
    for i in range(10):
        time.sleep(1)
        try:
            req = urllib.request.urlopen('http://localhost:8000/health', timeout=5)
            if req.status == 200:
                print("   Server is ready!")
                break
        except:
            pass
    else:
        print("   Server failed to start!")
        proc.terminate()
        return

    # Test system status
    print("\n2. Testing system status...")
    try:
        req = urllib.request.urlopen('http://localhost:8000/api/v1/system/status', timeout=10)
        data = json.loads(req.read().decode())
        print(f"   Status: {json.dumps(data, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")

    # Test health
    print("\n3. Testing health endpoint...")
    try:
        req = urllib.request.urlopen('http://localhost:8000/health', timeout=10)
        data = json.loads(req.read().decode())
        print(f"   Health: {json.dumps(data, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")

    # Test agents list
    print("\n4. Testing agents list...")
    try:
        req = urllib.request.urlopen('http://localhost:8000/api/v1/system/agents', timeout=10)
        data = json.loads(req.read().decode())
        print(f"   Agents: {json.dumps(data, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")

    # Trigger a PULSE scan
    print("\n5. Triggering PULSE scan...")
    try:
        req = urllib.request.Request(
            'http://localhost:8000/api/v1/system/scan/trigger?scan_type=PULSE',
            data=b'',
            method='POST'
        )
        resp = urllib.request.urlopen(req, timeout=60)
        data = json.loads(resp.read().decode())
        print(f"   Scan Result: {json.dumps(data, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")

    # Check recommendations
    print("\n6. Checking recommendations...")
    try:
        req = urllib.request.urlopen('http://localhost:8000/api/v1/recommendations', timeout=10)
        data = json.loads(req.read().decode())
        print(f"   Recommendations: {json.dumps(data, indent=2)}")
    except Exception as e:
        print(f"   Error: {e}")

    # Open browser
    print("\n" + "=" * 60)
    print("Server is running at: http://localhost:8000")
    print("API docs at: http://localhost:8000/docs")
    print("=" * 60)
    print("\nPress Enter to stop the server...")
    input()

    # Cleanup
    proc.terminate()
    proc.wait()
    print("Server stopped.")


if __name__ == "__main__":
    run_test()
