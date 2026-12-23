import httpx

reply = httpx.post(
    "http://localhost:11434/api/chat",  # Ollama's address on your PC
    json={
        "model": "lfm3:latest",
        "messages": [{"role": "user", "content": "hi"}],
        "stream": False,  # send the whole answer at once
    },
    timeout=120,  # local models can be slow
)
print(reply.json()["message"]["content"])
