import wave
from piper import PiperVoice

print("JARVIS: Loading voice...")

voice = PiperVoice.load("en_US-john-medium.onnx")

text = "Hello Vikas. I am JARVIS. All systems are online. How may I assist you today?"

print("JARVIS: Generating speech...")

with wave.open("jarvis_voice.wav", "wb") as wav_file:
    voice.synthesize_wav(text, wav_file)

print("JARVIS: Speech generated successfully.")
print("JARVIS: Playing audio...")

import sounddevice as sd
import soundfile as sf

audio, sample_rate = sf.read("jarvis_voice.wav")
sd.play(audio, sample_rate)
sd.wait()

print("JARVIS: Voice test complete.")