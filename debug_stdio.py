
import subprocess
import json
import sys
import os

# Set env vars if not present
env = os.environ.copy()
env["BITBUCKET_URL"] = "https://bitbucket.org"
env["BITBUCKET_TOKEN"] = "mock_token"

def test_server():
    print(f"Starting server process using {sys.executable}...")
    try:
        # Run via -m to ensure we use the same python environment
        process = subprocess.Popen(
            [sys.executable, "-m", "bitbucket_mcp.server"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env
        )

        # JSON-RPC Initialize Request
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05", # Try a recent version or default
                "capabilities": {},
                "clientInfo": {"name": "test-client", "version": "1.0"}
            }
        }

        print("Sending initialize request...")
        stdout, stderr = process.communicate(input=json.dumps(init_request) + "\n", timeout=5)
        
        print(f"STDOUT: {stdout[:500]}") 
        print(f"STDERR: {stderr}")
        
        if "jsonrpc" in stdout and "result" in stdout:
            print("SUCCESS: Server responded to handshake.")
        else:
            print("FAILURE: Server did not respond as expected.")

    except subprocess.TimeoutExpired:
        print("TIMEOUT: Server did not respond in 5 seconds.")
        process.kill()
        out, err = process.communicate()
        print(f"Post-timeout stdout: {out}")
        print(f"Post-timeout stderr: {err}")
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    test_server()
