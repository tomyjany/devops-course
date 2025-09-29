from fastapi import FastAPI, Response
import os
import time
from datetime import datetime, timezone
import requests
app = FastAPI()

def get_timestamp() -> str:
    # ISO 8601 in UTC (e.g., "2025-09-29T15:49:44.670000+00:00")
    # return datetime.now(timezone.utc).isoformat()
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def get_uptime_hours() -> int:
    try:
        with open("/proc/uptime", "r") as f:
            first = f.read().split()[0]
            seconds = float(first)
            return int(seconds // 3600)
    except Exception:
        return int(time.monotonic() // 3600)

def get_free_disk_mb(path: str = "/") -> int:
    st = os.statvfs(path)
    free_bytes = st.f_bavail * st.f_frsize
    return free_bytes // (1024 * 1024)

def getLogMessage():
    log_message = (
        f"{get_timestamp()}: uptime {get_uptime_hours()} hours, "
        f"free disk in root {get_free_disk_mb('/')} MBytes"
    )
    return log_message
@app.get("/status")
def status():
    service_1_log = getLogMessage()
    try:
        r = requests.post(
            "http://storage:80/log",               # <-- correct port
            data=service_1_log.encode("utf-8"),
            headers={"Content-Type": "text/plain; charset=utf-8"},
            timeout=10,
        )
        r.raise_for_status()
        with open("/vstorage", "a") as file:
            file.write(service_1_log + "\n")
        #
        response = requests.post(f'http://service2:8080/', timeout=10)
        print(response)
        service_2_log = response.text

        # return {"This is the response from service 2 ": response.text}
        return Response(content=f"{service_1_log}\n{service_2_log}", media_type="text/plain")
    except requests.RequestException as e:
        return Response(
            content=f"post to storage failed: {e}",
            status_code=502,
            media_type="text/plain; charset=utf-8",
        )


@app.get("/log")
def get_logs():
    response = requests.get(f'http://storage:80/log', timeout=10)
    return Response(content=response.text, media_type="text/plain")

