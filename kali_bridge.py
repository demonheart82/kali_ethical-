import http.server
import socketserver
import json
import subprocess
import threading
import sys
import argparse
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- Bridge Protocol Explanation ---
# The kali_bridge.py script acts as an operational bridge, allowing an AI Security Assistant
# (typically a web application) to execute commands on the local system.
#
# It exposes a simple HTTP POST endpoint '/execute' that expects a JSON payload
# containing a 'command' string.
# The script executes this command using subprocess.run, capturing its stdout and stderr,
# and returns the result as a JSON response.
#
# Security considerations:
# - A security warning banner is displayed on startup.
# - All received commands are logged locally.
# - CORS headers are set to allow any origin to facilitate web integration.
#
# Additionally, it supports a standalone CLI mode for direct command execution.
# --- End Bridge Protocol Explanation ---

PORT = 8080
COMMAND_TIMEOUT = 30  # seconds

class KaliBridgeHandler(http.server.BaseHTTPRequestHandler):
    def _set_headers(self, status_code=200, content_type='application/json'):
        self.send_response(status_code)
        self.send_header('Content-type', content_type)
        # Security: Allow requests from any origin for web assistant integration
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()

    def do_OPTIONS(self):
        # Handle pre-flight CORS requests
        self._set_headers(200)

    def do_POST(self):
        if self.path == '/execute':
            try:
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                request_json = json.loads(post_data.decode('utf-8'))
                command = request_json.get('command')

                if not command:
                    self._set_headers(400)
                    self.wfile.write(json.dumps({"error": "No 'command' provided"}).encode('utf-8'))
                    return

                # Security: Log every command received
                logging.info(f"Received command: '{command}'")

                try:
                    # Security: Execute the command with a timeout
                    result = subprocess.run(
                        command,
                        shell=True,
                        capture_output=True,
                        text=True,
                        timeout=COMMAND_TIMEOUT,
                        check=False # Do not raise an exception for non-zero exit codes
                    )
                    response_data = {
                        "command": command,
                        "stdout": result.stdout,
                        "stderr": result.stderr,
                        "returncode": result.returncode
                    }
                    self._set_headers(200)
                    self.wfile.write(json.dumps(response_data).encode('utf-8'))

                except subprocess.TimeoutExpired:
                    logging.warning(f"Command '{command}' timed out after {COMMAND_TIMEOUT} seconds.")
                    self._set_headers(408) # Request Timeout
                    self.wfile.write(json.dumps({"error": f"Command timed out after {COMMAND_TIMEOUT} seconds"}).encode('utf-8'))
                except Exception as e:
                    logging.error(f"Error executing command '{command}': {e}")
                    self._set_headers(500)
                    self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))

            except json.JSONDecodeError:
                logging.error("Invalid JSON received.")
                self._set_headers(400)
                self.wfile.write(json.dumps({"error": "Invalid JSON format"}).encode('utf-8'))
            except Exception as e:
                logging.error(f"Unexpected error in POST handler: {e}")
                self._set_headers(500)
                self.wfile.write(json.dumps({"error": f"Internal server error: {e}"}).encode('utf-8'))
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Endpoint not found"}).encode('utf-8'))

def run_bridge_server():
    """Starts the HTTP server in a separate thread."""
    with socketserver.TCPServer(('', PORT), KaliBridgeHandler) as httpd:
        logging.info(f"Serving Kali Ethical Operational Engine on port {PORT}")
        logging.info("--- Security Warning ---")
        logging.info("This bridge allows remote execution of commands. Ensure you understand the risks.")
        logging.info("--- End Security Warning ---")
        httpd.serve_forever()

def run_cli_mode():
    """Allows direct command input from the local terminal."""
    print("\n--- Kali Ethical Operational Engine CLI Mode ---")
    print("Type 'exit' or 'quit' to stop.")
    print("--- Security Warning ---")
    print("Commands executed here directly interact with your system.")
    print("--- End Security Warning ---")
    while True:
        try:
            command = input("\nKALI> ")
            if command.lower() in ['exit', 'quit']:
                print("Exiting CLI mode.")
                break

            if not command.strip():
                continue

            # Security: Log every command received in CLI mode
            logging.info(f"CLI command: '{command}'")

            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=COMMAND_TIMEOUT,
                check=False
            )
            print(f"Stdout:\n{result.stdout.strip()}")
            print(f"Stderr:\n{result.stderr.strip()}")
            print(f"Return Code: {result.returncode}")

        except subprocess.TimeoutExpired:
            print(f"Error: Command timed out after {COMMAND_TIMEOUT} seconds.")
        except Exception as e:
            print(f"Error executing command: {e}")

def main():
    parser = argparse.ArgumentParser(description="Kali Ethical Operational Engine Bridge.")
    parser.add_argument('--cli', action='store_true',
                        help='Run in standalone CLI mode in addition to the bridge.')
    args = parser.parse_args()

    # Start the HTTP server in a background thread
    server_thread = threading.Thread(target=run_bridge_server, daemon=True)
    server_thread.start()

    if args.cli:
        run_cli_mode()
        # If CLI mode exits, the main thread will terminate, stopping the daemon server_thread
    else:
        # If not in CLI mode, keep the main thread alive to allow the server thread to run
        # This could be done by a simple loop or joining the thread if we wanted to wait
        # For a daemon thread, a simple sleep or joining is often used in main scripts
        # to prevent the main thread from exiting prematurely.
        # For this exercise, the prompt implies the bridge runs continuously,
        # so we let the daemon thread handle it and the script will exit if terminated externally.
        try:
            while True:
                threading.Event().wait(3600) # Keep main thread alive, check every hour for termination
        except KeyboardInterrupt:
            logging.info("Bridge server stopped by KeyboardInterrupt.")
            sys.exit(0)

if __name__ == "__main__":
    main()
