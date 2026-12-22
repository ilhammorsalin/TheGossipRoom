from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI()


rooms = {}


async def echo_text(ws: WebSocket, room: str, name: str):
    while True:
        text = await ws.receive_text()
        for caller in rooms[room]:
            await caller.send_text(name + " : " + text)


@app.websocket("/ws/{room}/{name}")
async def echo(ws: WebSocket, room: str, name: str):
    await ws.accept()
    rooms.setdefault(room, []).append(ws)
    try:
        await echo_text(ws, room, name)
    except WebSocketDisconnect:
        rooms[room].remove(ws)
        print("Client disconnected")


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
