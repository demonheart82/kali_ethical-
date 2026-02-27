# Kali Ethical Operational Engine (kali_bridge.py)

The `kali_bridge.py` script serves as a lightweight, operational bridge for integrating AI Security Assistants with your local Kali Linux environment. It provides a secure (with appropriate warnings) and efficient way for a web-based AI assistant to execute commands on your system and retrieve their output.

## Features

-   **Lightweight HTTP Server:** Built with Python's `http.server`, listening on port 8080.
-   **`/execute` POST Endpoint:** Accepts JSON payloads `{"command": "string"}` to run shell commands.
-   **Command Execution:** Utilizes `subprocess.run` with a 30-second timeout.
-   **Output Capture:** Returns `stdout`, `stderr`, and `returncode` in a JSON response.
-   **Security Measures:**
    -   "Security Warning" banner on startup.
    -   Logging of every received command to the local terminal.
    -   CORS headers (`Access-Control-Allow-Origin: *`) to allow integration with web applications.
-   **Standalone CLI Mode:** Execute commands directly from your local terminal with the `--cli` flag.
-   **PEP 8 Compliant:** Clean, readable code with comments explaining the bridge protocol.

## Prerequisites

-   Python 3.x
-   `gemini-cli` (or an equivalent generative AI CLI tool) for initial code generation.
-   Basic Linux environment (Kali Linux recommended for security tooling context).

## Installation and Setup

### Step 1: Install `gemini-cli` (if not already installed)

If you haven't installed the Google Generative AI CLI, you can do so via pip:

```bash
pip install -U google-generativeai
# Set your Gemini API key (replace with your actual key)
export API_KEY="YOUR_GEMINI_API_KEY"
```

### Step 2: Generate the `kali_bridge.py` Code

Use the `gemini-cli` with the provided prompt to generate the script. The prompt defines the architecture, security constraints, and bridge protocol.

```bash
# Ensure you are in the directory where you want to create the file.
gemini-cli "Act as a Senior Security Engineer. Generate a Python script named 'kali_bridge.py' that serves as an operational bridge for an AI Security Assistant. Requirements: 1. Create a lightweight HTTP server using 'http.server' listening on port 8080. 2. Implement a POST endpoint at '/execute' that accepts JSON: {\"command\": \"string\"}. 3. The script must execute the received command using 'subprocess.run' with a 30-second timeout and return the stdout/stderr as JSON. 4. Security: - Add a 'Security Warning' banner on startup. - Implement a simple logging system to print every command received to the local terminal. - Ensure CORS headers are set to allow requests from any origin (Access-Control-Allow-Origin: *). 5. Add a standalone CLI mode: If run with '--cli', it should allow the user to type commands directly into a local loop while the bridge runs in a background thread. 6. Use clean, PEP 8 compliant code with comments explaining the bridge protocol." > kali_bridge.py
```
**Note:** The prompt above is a simplified version for demonstration. The full prompt used to generate the script might be more detailed depending on your Gemini CLI capabilities.

### Step 3: Install Dependencies

The script primarily uses standard Python libraries. Ensure your system's Python environment is up-to-date.

```bash
sudo apt update
sudo apt install python3 python3-pip -y
# 'requests' is not strictly required by the bridge itself but useful for client-side
# interactions if you develop tools that communicate with the bridge.
# pip install requests
```

## Usage

You can run the `kali_bridge.py` in two primary modes:

### 1. Bridge Mode (for Web Assistant Integration)

This mode starts the HTTP server, allowing a web-based AI security assistant to send commands to your local system.

```bash
python3 kali_bridge.py
```

The server will start on `http://localhost:8080`.

**Example `curl` request to the bridge:**

```bash
curl -X POST \
     -H "Content-Type: application/json" \
     -d '{"command": "ls -la /"}' \
     http://localhost:8080/execute
```

Expected JSON response:

```json
{
  "command": "ls -la /",
  "stdout": "total 68\ndrwxr-xr-x   1 root root  4096 Feb 27 10:00 bin\ndrwxr-xr-x   1 root root  4096 Feb 27 10:00 dev\n...",
  "stderr": "",
  "returncode": 0
}
```

### 2. Hybrid Mode (with Local CLI Access)

This mode runs the HTTP server in the background and provides a local command-line interface for direct interaction.

```bash
python3 kali_bridge.py --cli
```

You will be presented with a `KALI>` prompt where you can type commands. Type `exit` or `quit` to stop the CLI mode. The bridge server will continue running until the script is terminated.

## Deployment Considerations

For production deployments, consider the following:

-   **Firewall Rules:** Restrict access to port 8080 only to trusted IP addresses or networks.
-   **HTTPS:** For external access, proxy the bridge through a web server (e.g., Nginx, Apache) configured with HTTPS to encrypt traffic.
-   **User Permissions:** Run the script with the minimum necessary user permissions. Avoid running as `root` unless absolutely essential for specific tools.
-   **Monitoring:** Implement system-level monitoring to track bridge activity and resource usage.

## ⚠️ Security Warning ⚠️

**This tool allows for the remote execution of commands on your system.**

-   **Review Code:** Always thoroughly review the `kali_bridge.py` script before running it, especially if generated by an AI, to understand its functionality and ensure no unintended or malicious code is present.
-   **Trust Your AI Assistant:** Only integrate this bridge with trusted AI security assistants.
-   **Command Sanitization:** Ensure that any AI assistant interacting with this bridge performs robust sanitization and validation of commands before sending them to prevent injection attacks.
-   **Environment Isolation:** For highly sensitive operations, consider running the bridge and its associated tools within a contained environment (e.g., Docker container, VM) with restricted network access.

Use this bridge responsibly and be fully aware of the security implications.
