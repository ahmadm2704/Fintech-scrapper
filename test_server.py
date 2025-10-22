#!/usr/bin/env python3
"""
Quick Server Test
Tests if the FinTech Forecaster server is running
"""

import requests
import time
import sys

def test_server():
    """Test if the server is running."""
    print("FinTech Forecaster - Server Test")
    print("=" * 40)
    
    # Wait a moment for server to start
    print("Waiting for server to start...")
    time.sleep(3)
    
    try:
        # Test health endpoint
        response = requests.get('http://localhost:5000/api/health', timeout=5)
        if response.status_code == 200:
            print("[SUCCESS] Server is running!")
            print(f"   Status Code: {response.status_code}")
            print(f"   Response: {response.text}")
            print("\nYour dashboard is available at:")
            print("   http://localhost:5000")
            print("   http://127.0.0.1:5000")
            return True
        else:
            print(f"[ERROR] Server responded with status: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("[ERROR] Server not responding - connection refused")
        print("   Make sure the server is running")
        return False
    except requests.exceptions.Timeout:
        print("[ERROR] Server timeout - taking too long to respond")
        return False
    except Exception as e:
        print(f"[ERROR] Error testing server: {e}")
        return False

if __name__ == '__main__':
    success = test_server()
    if success:
        print("\nYour FinTech Forecaster is ready!")
        print("   Open your browser to http://localhost:5000")
    else:
        print("\nServer test failed")
        print("   Try running: python main.py server")
    
    sys.exit(0 if success else 1)