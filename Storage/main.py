from fastapi import FastAPI, Response, Body

app = FastAPI()

@app.get("/log")
def read_logs():
    with open("logs.txt", "r") as file:
        logs = file.read()
    return Response(content=logs, media_type="text/plain")

@app.post("/log")
def write_log(log_message: str = Body(..., media_type="text/plain")):
    with open("logs.txt", "a+", encoding="utf-8") as f:
        f.write(log_message + "\n")
    return Response(status_code=204)
