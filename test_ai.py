import ollama

response = ollama.chat(
    model="qwen2.5:7b",
    messages=[
        {
            "role": "system",
            "content": "You are JARVIS, a personal AI assistant."
        },
        {
            "role": "user",
            "content": "Introduce yourself."
        }
    ]
)

print("\nJARVIS:", response["message"]["content"])