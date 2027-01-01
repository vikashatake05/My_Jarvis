import sounddevice as sd
from scipy.io.wavfile import write
import numpy as np
from faster_whisper import WhisperModel

SAMPLE_RATE = 16000
DURATION = 8

print("\nJARVIS: Initializing microphone...")

# Record audio
print("JARVIS: Listening... Speak now!")

audio = sd.rec(
    int(DURATION * SAMPLE_RATE),
    samplerate=SAMPLE_RATE,
    channels=1,
    dtype="float32"
)

sd.wait()

# Normalize microphone volume
peak = np.max(np.abs(audio))

if peak > 0:
    audio = audio / peak * 0.8

sd.wait()

print("JARVIS: Recording complete.")

# Save recording
audio_int16 = (audio * 32767).astype(np.int16)
write("test_audio.wav", SAMPLE_RATE, audio_int16)

print("JARVIS: Audio saved.")

# Load Whisper model
print("\nJARVIS: Loading speech recognition model...")

model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8"
)

# Convert speech to text
print("\nJARVIS: Transcribing your voice...")

segments, info = model.transcribe(
    "test_audio.wav",
    beam_size=5,
    vad_filter=True,
    language="en"
)

text = " ".join(segment.text for segment in segments)

print("\n================================")
print("JARVIS HEARD:", text)
print("================================")