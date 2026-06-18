# Secure IoT Control System

A lightweight, secure command-and-control (C&C) framework designed for managing remote IoT devices (specifically optimized for Raspberry Pi and simulating environments on Laptops) over an SSL/TLS-encrypted TCP connection.

The system features real-time command execution, system monitoring, latency logging, and simulation fallback for development on non-Pi hardware.

<p align="center">
  <img src="raspberry_pi.jpg" alt="Target Hardware: Raspberry Pi 4 Model B" width="300" />
</p>

---

## Architecture Overview

The system consists of three main components:

```
                  +--------------------------------+
                  |            Server              |
                  |     (server/controller.py)     |
                  +---------------+----------------+
                                  |
                   SSL/TLS TCP    |  Commands &
                   Connection     |  Responses
                                  v
                  +--------------------------------+
                  |            Device              |
                  |       (device/client.py)       |
                  +---------------+----------------+
                                  |
                                  | Uses
                                  v
                  +--------------------------------+
                  |       Hardware Control         |
                  |  (device/hardware_control.py)  |
                  +--------------------------------+
```

1. **Server (`server/controller.py`)**: Runs an SSL-encrypted multi-threaded TCP server that listens for incoming device connections, registers them, and exposes an interactive CLI prompt to send commands and log latency.
2. **Device Client (`device/client.py`)**: Connects securely to the controller server, authenticates, listens for commands, and sends back the output of execution. Includes automatic reconnection logic.
3. **Hardware Control Handler (`device/hardware_control.py`)**: Auto-detects whether the client is running on a Raspberry Pi or a standard computer, executing hardware-level queries (e.g., CPU temp, rebooting) or simulating them on a laptop.
4. **Analysis Log (`analysis/latency_results.csv`)**: Keeps track of all commands sent to devices and registers their round-trip latency in milliseconds.

---

## Features

- **Secure SSL/TLS Communication**: Encrypted control session utilizing server certificate verification (`ssl_cert/server.crt`).
- **Hardware Auto-Detection**: Dynamically switches between Raspberry Pi execution and simulated responses on laptops.
- **Interactive CLI**: Remote administration CLI on the server side to issue commands dynamically to specific connected devices.
- **Latency Monitoring**: Automatically measures and records the round-trip time (RTT) for every command sent to a device, logging results into a CSV file.
- **System Diagnostics**: Commands to view CPU temperature, disk usage, uptime, system logs, and general host system details.
- **Arbitrary Command Execution**: Supports sending custom shell commands using `RUN <command>`.
- **Auto-Reconnect**: Resilient device client that attempts connection recovery every 5 seconds in case of network drops.

---

## Project Structure

```
iot-control-system/
├── analysis/
│   └── latency_results.csv     # Auto-generated CSV recording command latencies
├── device/
│   ├── client.py               # Main daemon connecting to the server
│   ├── hardware_control.py     # Hardware logic (Pi detection and simulations)
│   └── ssl_cert/
│       └── server.crt          # SSL certificate copy for client verification
└── server/
    ├── controller.py           # Multi-threaded SSL TCP server
```

---

## Setup & Configuration

### Prerequisites
- Python 3.x
- OpenSSL (to generate certificates if running custom certs)

### SSL Certificates
For secure TLS wrapping, the server requires a certificate chain and private key.
Place your certificate and key files in a folder named `ssl_cert` inside the `server/` directory:
- `server/ssl_cert/server.crt`
- `server/ssl_cert/server.key`

Ensure the client has access to `server.crt` in `device/ssl_cert/server.crt` to successfully authenticate the server.

### Network Settings
- **Server**: Listens on port `9000` by default (defined in `server/controller.py` as `PORT = 9000`).
- **Client**: Connects to `SERVER_IP` (configured in `device/client.py` as `10.220.212.202` on `PORT = 9002`).

> [!NOTE]
> Make sure the ports match on both the client and server configuration in your deployment setup (e.g., update `PORT` in either file to align them).

---

## Usage Guide

### 1. Starting the Server
Navigate to the `server` directory and run:
```bash
python controller.py
```
This will initialize the SSL TCP server on port `9000` and wait for device registrations.

### 2. Launching the Device Client
Navigate to the `device` directory and run:
```bash
python client.py
```
- You will be prompted to enter a unique **Device ID** (e.g., `pi_01`).
- The client will establish a secure TLS handshake with the server and authenticate using the default token.

### 3. Issuing Commands
Once the client is registered, the server terminal will present an interactive prompt:
```
Command for pi_01: 
```

#### Supported Commands:
| Command | Action / Description | Pi Behavior | Laptop Behavior (Simulated) |
| :--- | :--- | :--- | :--- |
| `STATUS` | Get general device uptime and status | System Uptime | Laptop status & LED state |
| `SYSINFO` | Retrieve kernel details | Runs `uname -a` | Runs `uname -a` / OS details |
| `UPTIME` | Retrieve device uptime details | Runs `uptime` | Runs `uptime` |
| `DISK` | Retrieve primary disk usage | Runs `df -h` | Runs `df -h` |
| `GET_TEMP` | Read current CPU temperature | Reads `vcgencmd measure_temp` | Simulates 45°C |
| `GET_CPU` | Query CPU utilization | Extracts from `top` | Simulates 30% |
| `TURN_LED_ON` | Toggle virtual/physical LED ON | LED state (Requires Pi setup) | Simulates LED status "ON" |
| `TURN_LED_OFF` | Toggle virtual/physical LED OFF | LED state (Requires Pi setup) | Simulates LED status "OFF" |
| `REBOOT` | Reboot the device system | Runs `sudo reboot` | Simulates reboot message |
| `GET_TIME` | Retrieve device system clock | Returns current local time | Returns current local time |
| `RUN <cmd>` | Execute arbitrary shell commands | Runs shell command | Runs shell command |
| `ECHO <msg>` | Echo a message back | Echoes message | Echoes message |

---

## Latency Logs & Analysis

The server logs latency statistics to `analysis/latency_results.csv` after every command execution. The CSV has the following structure:

```csv
device_id,command,latency_ms
pi_01,TURN_LED_OFF,1.003
pi_01,STATUS,0.998
```

You can import this CSV into pandas or other data visualization libraries to analyze connection performance and commands execution overhead.

---

## License
This project is open-source and available under the MIT License.
