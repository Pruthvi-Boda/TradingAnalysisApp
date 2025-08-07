"""
Simple script to start the API server
"""

import subprocess
import sys
import time

if __name__ == "__main__":
    print("Starting Trading Analysis API Server...")
    print("Press Ctrl+C to stop the server")
    
    try:
        # Start the server
        result = subprocess.run([
            sys.executable, 
            "api_server_fixed.py"
        ], check=True)
        
    except KeyboardInterrupt:
        print("\nShutting down server...")
    except subprocess.CalledProcessError as e:
        print(f"Server failed to start: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)
