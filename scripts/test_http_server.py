"""Quick test script to verify HTTP server works."""
import sys
import time
import subprocess
import requests
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_http_server():
    """Test the HTTP server endpoints."""
    print("=" * 60)
    print("HTTP Server Quick Test")
    print("=" * 60)

    # Start the server in background
    print("\n1. Starting HTTP server...")
    server_process = subprocess.Popen(
        [sys.executable, "app.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    # Wait for server to start
    time.sleep(3)

    try:
        base_url = "http://127.0.0.1:8000"

        # Test 1: Health check
        print("\n2. Testing health check...")
        response = requests.get(f"{base_url}/health")
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

        # Test 2: List tools
        print("\n3. Testing tools/list...")
        response = requests.post(f"{base_url}/tools/list")
        print(f"   Status: {response.status_code}")
        data = response.json()
        print(f"   Response: {data}")
        # Handle both wrapped and unwrapped responses
        if data:
            tools = data.get("tools") or data.get("result", {}).get("tools", [])
            print(f"   Tools count: {len(tools) if tools else 0}")
        assert response.status_code == 200

        # Test 3: Create receipt
        print("\n4. Testing receipt creation...")
        response = requests.post(
            f"{base_url}/tools/call",
            json={
                "name": "receipt.create",
                "arguments": {
                    "payer_name": "Test Payer",
                    "payee_name": "Test Payee",
                    "amount": "100.00",
                    "currency": "USD",
                    "description": "Test receipt",
                },
            },
        )
        print(f"   Status: {response.status_code}")
        data = response.json()
        print(f"   Response keys: {list(data.keys())}")
        if "result" in data:
            print(f"   Receipt ID: {data['result'].get('id', 'N/A')}")
            print(f"   Serial: {data['result'].get('serial_number', 'N/A')}")
        assert response.status_code == 200

        # Test 4: List resources
        print("\n5. Testing resources/list...")
        response = requests.post(f"{base_url}/resources/list")
        print(f"   Status: {response.status_code}")
        data = response.json()
        print(f"   Response: {data}")
        if data:
            resources = data.get("resources") or data.get("result", {}).get("resources", [])
            print(f"   Resources count: {len(resources) if resources else 0}")
        assert response.status_code == 200

        # Test 5: Read resource
        print("\n6. Testing resources/read...")
        response = requests.post(
            f"{base_url}/resources/read", json={"uri": "receipts://recent?limit=5"}
        )
        print(f"   Status: {response.status_code}")
        assert response.status_code == 200

        print("\n" + "=" * 60)
        print("✅ All HTTP tests passed!")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        raise

    finally:
        # Stop server
        print("\n7. Stopping server...")
        server_process.terminate()
        server_process.wait()
        print("   Server stopped")


if __name__ == "__main__":
    test_http_server()
