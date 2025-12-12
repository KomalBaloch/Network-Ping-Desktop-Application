import subprocess
from datetime import datetime


def ping_ip(ip: str):
    """
    Returns: (status, response_ms, timestamp)
    Example: ("Connected", 23.4, "2025-01-01 12:30:00")
    """

    try:
        # Windows ping command
        result = subprocess.run(
            ["ping", "-n", "1", "-w", "1000", ip],
            capture_output=True,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )

        output = result.stdout

        if "TTL" in output:
            # Extract ping time
            ms = 0
            for line in output.splitlines():
                if "Average" in line or "time=" in line:
                    try:
                        if "time=" in line:
                            ms = float(line.split("time=")[1].split("ms")[0])
                    except:
                        ms = 0
                    break

            return (
                "Connected",
                ms,
                datetime.now()
            )

        else:
            return (
                "Not Connected",
                0,
                datetime.now()
            )

    except Exception:
        return (
            "Error",
            0,
            datetime.now()
        )
