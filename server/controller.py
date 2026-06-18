import socket
import ssl
import threading
import time
import csv
import os

HOST = "0.0.0.0"
PORT = 9000

CERT = "ssl_cert/server.crt"
KEY = "ssl_cert/server.key"

LOG_FILE = "../analysis/latency_results.csv"

devices = {}

if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["device_id", "command", "latency_ms"])


def log_latency(device_id, command, latency):
    with open(LOG_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([device_id, command, latency])


def handle_device(conn, addr):

    print("Device connected:", addr)

    try:
        device_id = conn.recv(1024).decode().strip()
        devices[device_id] = conn

        print(f"{device_id} registered")

        while True:

            command = input(f"Command for {device_id}: ")

            start = time.time()
            conn.send(command.encode())

            response = conn.recv(1024).decode()

            latency = (time.time() - start) * 1000

            print("Response:", response)
            print("Latency:", latency, "ms")

            log_latency(device_id, command, latency)

    except:
        print("Device disconnected:", addr)
        conn.close()


def start_server():

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind((HOST, PORT))
    sock.listen(5)

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certfile=CERT, keyfile=KEY)

    print("Server started...")

    while True:

        client_socket, addr = sock.accept()
        conn = context.wrap_socket(client_socket, server_side=True)

        thread = threading.Thread(target=handle_device, args=(conn, addr))
        thread.start()


if __name__ == "__main__":
    start_server()