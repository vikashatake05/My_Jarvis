import sounddevice as sd
import soundfile as sf
import numpy as np
import requests
import wave
import re

from scipy.io.wavfile import write
from faster_whisper import WhisperModel
from piper import PiperVoice


# ==============================
# JARVIS CONFIGURATION
# ==============================

SAMPLE_RATE = 16000
DURATION = 8

API_URL = "http://127.0.0.1:8000/chat"
SESSION_ID = "vikas"

VOICE_MODEL = "en_US-john-medium.onnx"


# ==============================
# LOAD AI COMPONENTS
# ==============================

print("\nJARVIS: Initializing systems...")

print("JARVIS: Loading speech recognition...")
whisper_model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8"
)

print("JARVIS: Loading voice...")
piper_voice = PiperVoice.load(VOICE_MODEL)

print("JARVIS: All components loaded.")


# ==============================
# RECORD MICROPHONE
# ==============================

def record_audio():

    print("\nJARVIS: Listening... Speak now!")

    audio = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32"
    )

    sd.wait()

    audio_int16 = (audio * 32767).astype(np.int16)

    write("input_audio.wav", SAMPLE_RATE, audio_int16)

    print("JARVIS: Recording complete.")


# ==============================
# SPEECH TO TEXT
# ==============================

def speech_to_text():

    print("JARVIS: Understanding your speech...")

    segments, info = whisper_model.transcribe(
        "input_audio.wav",
        beam_size=5,
        vad_filter=True,
        language="en"
    )

    text = " ".join(segment.text.strip() for segment in segments)

    print("\nYOU:", text)

    return text.strip()


# ==============================
# SEND MESSAGE TO AI
# ==============================

def ask_jarvis(message):

    print("\nJARVIS: Thinking...")

    response = requests.post(
        API_URL,
        json={
            "message": message,
            "session_id": SESSION_ID
        },
        timeout=180
    )

    response.raise_for_status()

    reply = response.json()["reply"]

    print("\nJARVIS:", reply)

    return reply
#==============================
#clean_text function to remove unwanted characters
#==============================
def clean_for_speech(text):
    # Remove bold and italic Markdown
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
    text = re.sub(r'\*(.*?)\*', r'\1', text)

    # Remove Markdown headings
    text = re.sub(r'^#+\s*', '', text, flags=re.MULTILINE)

    # Convert numbered list markers into natural speech pauses
    text = re.sub(r'^\s*\d+[.)]\s*', '', text, flags=re.MULTILINE)

    # Remove bullet symbols
    text = re.sub(r'^\s*[-•]\s*', '', text, flags=re.MULTILINE)

    # Remove unnecessary spaces
    text = re.sub(r'[ \t]+', ' ', text)

    # Convert paragraph breaks into natural pauses
    text = re.sub(r'\n+', '\n', text)

    # Remove accidental spaces before punctuation
    text = re.sub(r'\s+([,.!?;:])', r'\1', text)

    return text.strip()
# ==============================
# TEXT TO SPEECH
# ==============================

def speak(text):
    print("\nJARVIS: Speaking...")

    speech_text = clean_for_speech(text)

    print("\nJARVIS: Clean speech text:")
    print(speech_text)

    with wave.open("jarvis_response.wav", "wb") as wav_file:
        piper_voice.synthesize_wav(speech_text, wav_file)

    audio, sample_rate = sf.read("jarvis_response.wav")

    sd.play(audio, sample_rate)
    sd.wait()

    print("JARVIS: Response complete.")
# ==============================
# MAIN PROGRAM
# ==============================

def main():

    print("\n================================")
    print("       J.A.R.V.I.S ONLINE")
    print("================================")

    try:

        record_audio()

        user_message = speech_to_text()

        if not user_message:
            print("JARVIS: I couldn't understand that.")
            return

        reply = ask_jarvis(user_message)

        speak(reply)

    except requests.exceptions.ConnectionError:

        print("\nJARVIS ERROR: Cannot connect to AI backend.")
        print("Check whether FastAPI is running.")

    except requests.exceptions.RequestException as error:

        print("\nJARVIS API ERROR:", error)

    except Exception as error:

        print("\nJARVIS SYSTEM ERROR:", error)


if __name__ == "__main__":
    main()