
import platform
import shutil
import os
import psutil

def get_system_info():
    """Return basic information about the Linux server."""

    disk = shutil.disk_usage("/")

    return {
        "hostname": platform.node(),
        "operating_system": platform.system(),
        "architecture": platform.machine(),
        "cpu_count": os.cpu_count(),
        "disk_total_gb": round(disk.total / (1024 ** 3), 2),
        "disk_used_gb": round(disk.used / (1024 ** 3), 2),
        "disk_free_gb": round(disk.free / (1024 ** 3), 2),
    }


def get_memory_info():
    """Return memory information from /proc/meminfo."""

    memory = {}

    with open("/proc/meminfo") as file:
        for line in file:
            key, value = line.split(":")
            memory[key] = int(value.strip().split()[0])

    total = memory["MemTotal"]
    available = memory["MemAvailable"]
    used = total - available

    return {
        "total_gb": round(total / (1024 ** 2), 2),
        "used_gb": round(used / (1024 ** 2), 2),
        "available_gb": round(available / (1024 ** 2), 2),
        "usage_percent": round(used / total * 100, 2),
    }


def get_cpu_load():
    """Return Linux CPU load averages."""

    load_1, load_5, load_15 = os.getloadavg()

    return {
        "load_1min": load_1,
        "load_5min": load_5,
        "load_15min": load_15,
        "cpu_count": os.cpu_count(),
    }
def get_cpu_utilization():
    """Return CPU utilization percentage."""

    utilization = psutil.cpu_percent(interval=0.5)

    return round(utilization, 2)

if __name__ == "__main__":
    print("=== SYSTEM INFORMATION ===")
    print(get_system_info())

    print("\n=== MEMORY INFORMATION ===")
    print(get_memory_info())

    print("\n=== CPU LOAD ===")
    print(get_cpu_load())
    
    print("\n=== CPU UTILIZATION ===")
    print(get_cpu_utilization())
