import numpy as np
import sounddevice as sd

def record_audio(duration, sample_rate=44100):
    # Records audio from the microphone for a given duration.
    print("Recording...")
    audio = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype=np.float32)
    sd.wait()
    print("Recording complete.")
    return audio.flatten(), sample_rate

def adjust_fps_and_window_by_user_tempo(user_tempo, min_bpm=60, max_bpm=180):
    # Calculates FPS and FFT window size based on user tempo
    tempo = max(min_bpm, min(max_bpm, user_tempo))
    fps = tempo / 60  # One frame per beat
    fft_window_seconds = 60 / tempo  # Duration of one beat
    return fps, fft_window_seconds

def freq_to_number(f):
    # Convert frequency (Hz) to a MIDI note number.
    return 69 + 12 * np.log2(f / 440.0)

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

def number_to_note(n):
    # Convert a MIDI note number to a note name.
    octave = int(n / 12 - 1)
    note = NOTE_NAMES[int(n % 12)]
    return f"{note}{octave}"
