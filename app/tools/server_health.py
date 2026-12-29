from app.tools.system_info import (
    get_system_info,
    get_memory_info,
    get_cpu_load,
    get_cpu_utilization
)

from app.tools.service_info import get_service_status


def get_server_health():

    return {
        "system": get_system_info(),
        "memory": get_memory_info(),
        "cpu": {
            **get_cpu_load(),
            "utilization_percent": get_cpu_utilization()
        },
        "services": [
            get_service_status("sshd"),
            get_service_status("firewalld"),
            get_service_status("podman")
        ]
    }


if __name__ == "__main__":
    import json

    report = get_server_health()

    print(json.dumps(report, indent=4))
