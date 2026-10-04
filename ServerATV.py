import subprocess
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

HOST = "10.0.0.3" 
PORT = 9988
PASSWORD_FILE = Path("/home/alby/projects/personal/ATV_BTForget/psw.txt")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class SuccessResponse(BaseModel):
    success: bool = True


def run(*cmd: str, password: bool = False) -> None:
    if password:
        subprocess.run(
            ["sudo", "-S", *cmd],
            input=PASSWORD_FILE.read_text() + "\n",
            text=True,
        )
    else:
        subprocess.run(list(cmd))


@app.get("/turnOffBluetooth", response_model=SuccessResponse)
def turn_off_bluetooth():
    # sudo apt install playerctl
    run("playerctl", "pause")
    run("systemctl", "restart", "bluetooth.service", password=True)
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