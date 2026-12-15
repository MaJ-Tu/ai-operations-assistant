import subprocess


def get_service_status(service_name):
    """
    Check whether a systemd service is active.
    """

    try:
        result = subprocess.run(
            ["systemctl", "is-active", service_name],
            capture_output=True,
            text=True,
            timeout=10
        )

        status = result.stdout.strip()

        return {
            "service": service_name,
            "status": status,
            "active": status == "active"
        }

    except subprocess.TimeoutExpired:
        return {
            "service": service_name,
            "status": "timeout",
            "active": False
        }


if __name__ == "__main__":

    services = [
        "sshd",
        "firewalld",
        "podman"
    ]

    for service in services:
        print(get_service_status(service))
