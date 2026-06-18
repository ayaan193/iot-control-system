import os

LED_STATE = "OFF"

def is_raspberry_pi():
    try:
        with open("/proc/device-tree/model", "r") as f:
            return "Raspberry Pi" in f.read()
    except:
        return False


def execute_command(command):
    global LED_STATE

    is_pi = is_raspberry_pi()

    # ---------- GET TEMPERATURE ----------
    if command == "GET_TEMP":
        try:
            if is_pi:
                temp = os.popen("vcgencmd measure_temp").read().strip()
                return f"Pi Temperature: {temp}"
            else:
                return "Laptop Temp: 45°C (simulated)"
        except:
            return "ERROR"

    # ---------- GET CPU ----------
    elif command == "GET_CPU":
        try:
            if is_pi:
                cpu = os.popen("top -bn1 | grep 'Cpu(s)'").read().strip()
                return f"Pi CPU: {cpu}"
            else:
                return "Laptop CPU: 30% (simulated)"
        except:
            return "ERROR"

    # ---------- GET UPTIME ----------
    elif command == "GET_UPTIME":
        try:
            uptime = os.popen("uptime").read().strip()
            return f"Uptime: {uptime}"
        except:
            return "ERROR"

    # ---------- GET DISK ----------
    elif command == "GET_DISK":
        try:
            disk = os.popen("df -h /").read().strip()
            return f"Disk Usage:\n{disk}"
        except:
            return "ERROR"

    # ---------- GET HOSTNAME ----------
    elif command == "GET_HOSTNAME":
        try:
            hostname = os.popen("hostname").read().strip()
            return f"Hostname: {hostname}"
        except:
            return "ERROR"

    # ---------- LED ON ----------
    elif command == "TURN_LED_ON":
        try:
            if is_pi:
                return "LED not supported, use GET_TEMP"
            else:
                LED_STATE = "ON"
                print("LED ON (laptop simulated)")
                return f"LED {LED_STATE} (laptop)"
        except:
            return "ERROR"

    # ---------- LED OFF ----------
    elif command == "TURN_LED_OFF":
        try:
            if is_pi:
                return "LED not supported, use GET_TEMP"
            else:
                LED_STATE = "OFF"
                print("LED OFF (laptop simulated)")
                return f"LED {LED_STATE} (laptop)"
        except:
            return "ERROR"

    # ---------- REBOOT ----------
    elif command == "REBOOT":
        try:
            if is_pi:
                os.system("sudo reboot")
                return "REBOOTING (Pi)"
            else:
                print("REBOOT (simulated)")
                return "REBOOT (laptop)"
        except:
            return "ERROR"
        # ---------- GET TIME ----------
    elif command == "GET_TIME":
        try:
            import time
            return f"Current Time: {time.ctime()}"
        except:
            return "ERROR"

    else:
        return "UNKNOWN_COMMAND"
    


def get_status():
    try:
        if is_raspberry_pi():
            cpu = os.popen("top -bn1 | grep 'Cpu(s)'").read().strip()
            temp = os.popen("vcgencmd measure_temp").read().strip()
            return f"{cpu} | {temp}"
        else:
            return f"Laptop Status | LED:{LED_STATE}"
    except:
        return "Status unavailable"