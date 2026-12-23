import re
import subprocess
from time import sleep
from pathlib import Path

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

HOST = "0.0.0.0"
PORT = 9988
PASSWORD_FILE = Path("/home/alby/projects/ATV_BTForget/psw.txt")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class SuccessResponse(BaseModel):
    success: bool = True


def run(*cmd: str, password: bool = False) -> subprocess.CompletedProcess:
    if password:
        return subprocess.run(
            ["sudo", "-S", *cmd],
            input=PASSWORD_FILE.read_text() + "\n",
            text=True,
            capture_output=True,
            check=True,
        )
    return subprocess.run(list(cmd), capture_output=True, text=True, check=True)


def connected_devices() -> list[str]:
    # bluetoothctl >= 5.62 supports filtering: "bluetoothctl devices Connected"
    out = run("bluetoothctl", "devices", "Connected").stdout
    return re.findall(r"Device ([0-9A-F:]{17})", out)


def disconnect_all():
    try:
        run("playerctl", "pause")
        for mac in connected_devices():
            run("bluetoothctl", "disconnect", mac, password=True)
        return SuccessResponse()
    except subprocess.CalledProcessError as e:
        raise HTTPException(status_code=500, detail=e.stderr or e.stdout)


def turn_on_bluetooth():
    # waiting for 2min thus to allow projecto to attach the stereo
    sleep(120)
    run("systemctl", "start", "bluetooth.service", password=True)


@app.get("/turnOffBluetooth", response_model=SuccessResponse)
def turn_off_bluetooth(background_tasks: BackgroundTasks):
    # disconnect_all()
    run("systemctl", "stop", "bluetooth.service", password=True)
    try:
        run("playerctl", "pause")
    except Exception as e:
        pass ## NO PLAYER FOUND, PROBABLY ALREADY CLOSED

    background_tasks.add_task(turn_on_bluetooth)
    return SuccessResponse()
   



@app.get("/pause", response_model=SuccessResponse)
def pause():
    run("playerctl", "pause")
    return SuccessResponse()


@app.get("/play", response_model=SuccessResponse)
def play():
    run("playerctl", "play")
    return SuccessResponse()


@app.get("/next", response_model=SuccessResponse)
def next():
    run("playerctl", "next")
    return SuccessResponse()


@app.get("/shuffle", response_model=SuccessResponse)
def shuffle():
    run("playerctl", "shuffle")
    return SuccessResponse()


if __name__ == "__main__":
    import uvicorn

    print("Server started...")
    uvicorn.run(app, host=HOST, port=PORT)
