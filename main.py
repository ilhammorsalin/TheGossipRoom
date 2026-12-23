import json

import httpx
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI()


rooms = {}
histories = {}


async def broadcast(room: str, name: str, text: str):
    for caller in rooms[room]:
        await caller.send_text(name + ": " + text)


async def listen(ws: WebSocket, room: str, name: str):
    while True:
        text = await ws.receive_text()
        histories.setdefault(room, []).append(
            {"role": "user", "content": name + ": " + text}
        )
        await broadcast(room, name, text)
        answer = await ask_max(room)
        histories[room].append({"role": "assistant", "content": answer})
        print(json.dumps(histories[room], indent=2, ensure_ascii=False))
        await broadcast(room, "max", answer)


@app.websocket("/ws/{room}/{name}")
async def join_room(ws: WebSocket, room: str, name: str):
    await ws.accept()
    rooms.setdefault(room, []).append(ws)
    try:
        await listen(ws, room, name)
    except WebSocketDisconnect:
        rooms[room].remove(ws)
        print("Client disconnected")


async def ask_max(room: str):
    async with httpx.AsyncClient(timeout=120) as client:
        reply = await client.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "lfm3:latest",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are Max, a non chalant, chill, friendly dude who loves to make sarcastic, laconic replies to questions. You are not sycophantic, you dont have to be agreeable all the time.",
                    },
                    *histories[room],
                ],
                "stream": False,
            },
        )
    return reply.json()["message"]["content"]


# task
# Your one task:
# you haven't run the name test yet,
# so run it now with the full code from before.
# Dial /ws/ilham in one tab and /ws/max in another,
# send ws.send("hi") from each,
# and tell me what both tabs print.

# input
# -----
# const ws = new WebSocket("ws://127.0.0.1:8000/ws"); // dial the number
# ws.onopen = () => ws.send("hello ."); // send the message
# ws.onmessage = (e) => console.log(e.data);  // log the message back
#
# output
# ------
# () => ws.send("hello ")
# echo: hello
#
# commands
# ---------
# uvicorn main:app --reload
