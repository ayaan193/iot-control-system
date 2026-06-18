import socket
import ssl
import time
import os
import platform
import json
from hardware_control import execute_command

SERVER_IP = "10.220.212.202"
PORT = 9002

DEVICE_ID = input("Enter device ID: ")

CERT_PATH = "ssl_cert/server.crt"

# -------------------- STATUS --------------------
def get_status():
    try:
        uptime = os.popen("uptime").read().strip()
        return f"{platform.system()} | {uptime}"
    except:
        return "Status unavailable"

# -------------------- COMMAND HANDLER --------------------
def handle_command(command):
    parts = command.split()

    if command == "STATUS":
        return get_status()

    elif command == "SYSINFO":
        return os.popen("uname -a").read()

    elif command == "UPTIME":
        return os.popen("uptime").read()

    elif command == "DISK":
        return os.popen("df -h").read()

    # ✅ UPDATED COMMAND LIST
    elif command in [
    "TURN_LED_ON", "TURN_LED_OFF", "REBOOT",
    "GET_TEMP", "GET_CPU", "GET_UPTIME",
    "GET_DISK", "GET_HOSTNAME", "GET_TIME"
]:
        return execute_command(command)

    elif len(parts) > 0 and parts[0] == "RUN":
        try:
            cmd = " ".join(parts[1:])
            return os.popen(cmd).read()
        except:
            return "Error executing command"

    elif len(parts) > 0 and parts[0] == "ECHO":
        return " ".join(parts[1:])

    else:
        return "Unknown command"

# -------------------- CLIENT --------------------
def start_client():
    while True:
        try:
            print("[*] Connecting...")

            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

            context = ssl.create_default_context()
            context.load_verify_locations(CERT_PATH)
            context.verify_mode = ssl.CERT_REQUIRED
            context.check_hostname = True  

            conn = context.wrap_socket(sock, server_hostname=SERVER_IP)
            conn.connect((SERVER_IP, PORT))

            print("[+] Connected to server")

            auth_data = {
                "device_id": DEVICE_ID,
                "token": "raspberry"
            }

            conn.sendall(json.dumps(auth_data).encode())

            while True:
                data = conn.recv(1024)

                if not data:
                    print("[-] Disconnected from server")
                    break

                command = data.decode().strip()
                print("[>] Command:", command)

                result = handle_command(command)

                response = f"ACK {command} {result}"
                conn.sendall(response.encode())
                

        except Exception as e:
            print("[!] Error:", e)
            print("[*] Reconnecting in 5 seconds...")
            time.sleep(5)

        finally:
            try:
                sock.close()
            except:
                pass

if __name__ == "__main__":
    start_client()