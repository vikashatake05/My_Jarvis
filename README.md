# J.A.R.V.I.S. - Personal AI Assistant

J.A.R.V.I.S. (Just A Rather Very Intelligent System) is a locally running, Python-based AI voice assistant. It connects a FastAPI backend to Ollama and the Qwen 2.5 7B language model, stores conversation history in SQLite, and provides a single-turn voice interaction using Faster-Whisper and Piper TTS.

The project is designed to grow into a personal desktop assistant. Features such as wake-word detection, continuous conversations, desktop automation, and integrations are planned, not implemented.

## Overview

The backend accepts chat messages over HTTP, sends them to the locally running Ollama model, and stores user and assistant messages in a local SQLite database. The separate voice program records a short microphone clip, transcribes it, sends the text to the backend, and reads the reply aloud.

All model inference is intended to run locally. The Ollama model and Piper voice files must be installed separately; large model weights, generated audio, and local databases are not part of this repository.

## Implemented features

- Local language-model inference through Ollama using `qwen2.5:7b`.
- FastAPI chat backend with `/`, `/chat`, and `/history/{session_id}` endpoints.
- SQLite conversation storage. The chat endpoint includes up to the last 20 stored messages for that session as model context.
- Microphone recording to an eight-second, mono, 16 kHz WAV file.
- English speech recognition using Faster-Whisper's `base` model with CPU `int8` computation and VAD filtering.
- Piper text-to-speech generation and local audio playback.
- A single voice-to-text-to-AI-to-speech interaction per program run.
- Basic Markdown cleanup before speech synthesis.
- Small manual smoke-test scripts for Ollama, microphone transcription, and Piper playback.

## Technology stack

| Area | Technology |
| --- | --- |
| Language | Python |
| HTTP API | FastAPI, Uvicorn, Pydantic |
| Local language model | Ollama, Qwen 2.5 7B |
| Conversation storage | SQLite (`sqlite3`, Python standard library) |
| Speech recognition | Faster-Whisper |
| Text-to-speech | Piper TTS |
| Audio input/output | sounddevice, SoundFile, NumPy, SciPy |
| API client | Requests |

## Architecture

```text
Microphone
    │  sounddevice records input_audio.wav
    ▼
voice_assistant.py ── Faster-Whisper (base, CPU/int8) ──► recognized text
    │
    │  POST /chat
    ▼
FastAPI (main.py) ── Ollama ── Qwen 2.5 7B
    │                       │
    └── SQLite history ◄────┘
    │
    ▼
Markdown cleanup ── Piper TTS ──► jarvis_response.wav ──► speakers
```

The database file is created in the current working directory when `main.py` is imported. Run commands from the project root so the database and audio files are created there.

## Requirements

- Windows 10 or later.
- Python and pip. Use a Python version for which the dependencies below provide Windows-compatible packages. This project has no declared Python-version metadata.
- Ollama for local LLM inference.
- A microphone and speakers or headphones for voice use.
- Sufficient disk space and memory for the selected language and speech models. Model files are downloaded separately and can be several gigabytes.

## Windows installation

Open PowerShell in the project directory:

```powershell
cd C:\Users\<you>\Desktop\My_Jarvis
```

### 1. Create and activate a virtual environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation, either allow activation for the current user according to your organization's policy, or use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### 2. Install Python dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

`faster-whisper` downloads its `base` speech-recognition model the first time the voice assistant starts. The model is cached by the library outside the source tree.

### 3. Install Ollama and the Qwen model

Install Ollama for Windows from [ollama.com/download](https://ollama.com/download), then open a new terminal and download the model used by the code:

```powershell
ollama pull qwen2.5:7b
ollama list
```

Make sure the Ollama service is running before starting the backend. Ollama normally runs as a Windows application/service after installation. If it is not already running, start it in a separate terminal with:

```powershell
ollama serve
```

The backend uses the fixed model name `qwen2.5:7b` in `main.py`; the model name is not currently configurable through an environment variable.

### 4. Set up the Piper voice

The voice assistant loads `en_US-john-medium.onnx` from the project root. Obtain that Piper voice model and its matching `.onnx.json` configuration from a trusted Piper voice distribution. The small configuration file `en_US-john-medium.onnx.json` is present in this repository; the `.onnx` model weights are intentionally excluded.

Place the matching model file next to `voice_assistant.py`:

```text
My_Jarvis\
├── en_US-john-medium.onnx
└── en_US-john-medium.onnx.json
```

Voice models have their own license and attribution terms. Review those terms before downloading or using a voice model.

## Run JARVIS

Start the backend from the project root in one activated virtual-environment terminal:

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Keep this terminal running. In a second activated virtual-environment terminal, from the same project root, start the one-shot voice assistant:

```powershell
python voice_assistant.py
```

The assistant records for eight seconds, transcribes English speech, sends it to the local backend, and plays the generated response. Run `python voice_assistant.py` again for another interaction. Windows may ask for microphone access.

## API testing

With Ollama and the FastAPI backend running, open the interactive API documentation at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs), or use PowerShell:

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:8000/
```

Send a chat request:

```powershell
$body = @{
    message = "Hello, introduce yourself."
    session_id = "demo"
} | ConvertTo-Json

Invoke-RestMethod -Uri http://127.0.0.1:8000/chat `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

Read the stored messages for that session:

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:8000/history/demo
```

The chat endpoint requires Ollama to be reachable and the `qwen2.5:7b` model to be available. The history endpoint returns the complete stored history for the requested session; only the most recent 20 messages are sent as context for a chat request.

## Project structure

```text
My_Jarvis/
├── main.py                       # FastAPI API, Ollama calls, and SQLite history
├── voice_assistant.py            # Microphone, transcription, API call, and speech playback
├── test_ai.py                    # Manual Ollama smoke test
├── voice_test.py                 # Manual microphone/transcription smoke test
├── tts_test.py                   # Manual Piper generation/playback smoke test
├── en_US-john-medium.onnx.json   # Piper voice configuration (not model weights)
├── requirements.txt              # Direct Python dependencies
├── README.md
└── .gitignore
```

At runtime, `main.py` creates `jarvis_memory.db`; the voice scripts create WAV files in the current working directory. Those generated files and the Piper `.onnx` model weights are ignored by Git.

## Current limitations

- Voice interaction is one-shot: each run records for a fixed eight seconds and then exits. There is no continuous conversation loop or wake-word detection.
- Speech recognition is configured for English and the Faster-Whisper `base` model on CPU.
- The model name, API URL, voice path, recording duration, sample rate, and voice-assistant session ID are constants in the Python source.
- The API has no authentication or authorization. It is bound to localhost in the instructions and should not be exposed to an untrusted network.
- Conversation history is stored as plain text in a local SQLite database without retention controls or encryption.
- The microphone and generated response are written to local WAV files during operation.
- There is no graphical desktop application or browser dashboard.
- Desktop/browser automation and external email/calendar integrations are not implemented.

## Roadmap (planned)

These are future development ideas and are not current features:

- Continuous voice conversations.
- Wake-word detection.
- Windows desktop application.
- Browser dashboard.
- Controlled desktop automation.
- Browser automation.
- Email and calendar integration.
- Advanced long-term memory.

## License

No project license has been specified or included. Until a license is added, the project remains under the default copyright terms; this README does not grant permission to reuse or redistribute it. Third-party packages, language models, and voice models have separate license terms.
