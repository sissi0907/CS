import tkinter as tk
import customtkinter as ctk
from PIL import Image, ImageTk
import time
import threading
import numpy as np
from collections import Counter

# Import processing functions
from processing.midi_processing import extract_expected_notes_by_measure
from processing.audio_processing import record_audio, adjust_fps_and_window_by_user_tempo

class MusicSheetScroller(ctk.CTkToplevel):
    def __init__(self, image_path, midi_file, mode="practice", tempo=60,
                 line_height=None, display_height=None,
                 line_measure_counts=None, beats_per_measure=4, master=None):
        if master:
            super().__init__(master)
        else:
            super().__init__()

        # Store all parameters for later use (for mode switching)
        self._score_params = {
            "image_path": image_path,
            "midi_file": midi_file,
            "mode": mode,
            "tempo": tempo,
            "display_height": display_height,
            "line_measure_counts": line_measure_counts,
            "beats_per_measure": beats_per_measure,
            "line_height": line_height,
            "master": master
        }

        self.image_path = image_path
        self.midi_file = midi_file
        self.mode = mode
        self.tempo = tempo
        self.beats_per_measure = beats_per_measure

        # Extract measures from the MIDI file 
        extracted_measures = extract_expected_notes_by_measure(midi_file)
        # Group measures into lines using the provided line_measure_counts.
        self.expected_note_lines = []
        index = 0
        for count in line_measure_counts:
            self.expected_note_lines.append(extracted_measures[index: index + count])
            index = index + count

        self.current_line_index = 0
        self.current_note_index = 0
        self.current_note_in_measure_index = 0

        # For performance mode scoring
        self.total_notes = sum(len(line) for line in self.expected_note_lines)
        self.correct_notes = 0

        self.canvas_width = 700  # fixed width
        original_image = Image.open(self.image_path)
        scale_factor = self.canvas_width / original_image.width
        new_width = self.canvas_width
        new_height = int(original_image.height * scale_factor)
        
        self.image = original_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        self.image_tk = ImageTk.PhotoImage(self.image)

        # Set Display Height
        if display_height is not None:
            self.canvas_height = display_height
        else:
            if line_height is not None:
                self.canvas_height = line_height
            else:
                self.canvas_height = new_height // len(self.expected_note_lines)

        # Set Line Height
        if line_height is None and len(self.expected_note_lines) > 0:
            self.line_height = new_height // len(self.expected_note_lines)
        else:
            if line_height is not None:
                self.line_height = line_height
            else:
                self.line_height = 100

        # Create canvas
        self.canvas = tk.Canvas(self, width=self.canvas_width, height=self.canvas_height,
                                bg="white", highlightthickness=0)
        self.canvas.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")
        self.image_item = self.canvas.create_image(0, 0, anchor=tk.NW, image=self.image_tk)
        self.canvas.config(scrollregion=(0, 0, self.image.width, self.image.height))
        self.canvas.yview_moveto(0)

        self.title("Music Sheet Scroller - Mode: " + self.mode)
        self.geometry("750x600")

        self.feedback_label = ctk.CTkLabel(self, text="Expected: " + self.get_current_expected_note())
        self.feedback_label.grid(row=1, column=0, columnspan=2, padx=10, pady=5, sticky="ew")

        self.start_note_button = ctk.CTkButton(self, text="Start Note Detection", command=self.start_note_detection)
        self.start_note_button.grid(row=2, column=0, padx=30, pady=5, sticky="ew", columnspan = 2)

        # Mode button
        self.mode_frame = ctk.CTkFrame(self)
        self.mode_frame.grid(row=3, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
        self.practice_button = ctk.CTkButton(self.mode_frame, text="Practice Mode", command=lambda: self.switch_mode("practice"))
        self.practice_button.grid(row=0, column=0, padx=5, pady=5)
        self.main_button = ctk.CTkButton(self.mode_frame, text="Main Mode", command=lambda: self.switch_mode("main"))
        self.main_button.grid(row=0, column=1, padx=5, pady=5)
        self.performance_button = ctk.CTkButton(self.mode_frame, text="Performance Mode", command=lambda: self.switch_mode("performance"))
        self.performance_button.grid(row=0, column=2, padx=5, pady=5)

        # Tempo entry
        self.tempo_frame = ctk.CTkFrame(self)
        self.tempo_frame.grid(row=4, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
        self.tempo_label = ctk.CTkLabel(self.tempo_frame, text="Tempo: " + str(self.tempo))
        self.tempo_label.grid(row=0, column=0, padx=5, pady=5)
        self.tempo_entry = ctk.CTkEntry(self.tempo_frame, placeholder_text="New Tempo")
        self.tempo_entry.grid(row=0, column=1, padx=5, pady=5)
        self.tempo_update_button = ctk.CTkButton(self.tempo_frame, text="Update Tempo", command=self.update_tempo)
        self.tempo_update_button.grid(row=0, column=2, padx=5, pady=5)

        # Auto Scrolling 
        if self.mode in ["main", "performance"]:
            self.is_scrolling = True
            self.scroll_thread = threading.Thread(target=self.auto_scroll, daemon=True)
            self.scroll_thread.start()
        else:
            self.is_scrolling = False

        self.is_detecting_notes = False
        self.note_thread = None

    def get_current_expected_note(self):
        if self.current_line_index < len(self.expected_note_lines):
            line = self.expected_note_lines[self.current_line_index]
            if self.current_note_index < len(line):
                measure = line[self.current_note_index]
                if measure and self.current_note_in_measure_index < len(measure):
                    note, duration = measure[self.current_note_in_measure_index]
                    return note + " (" + str(self.current_note_index + 1) + "/" + str(len(line)) + ")"
        return "None"

    def scroll_line(self):
        fraction_to_scroll = self.line_height / self.image.height
        current_fraction = self.canvas.yview()[0]
        new_fraction = current_fraction + fraction_to_scroll
        if new_fraction > 1.0:
            new_fraction = 1.0
        self.canvas.yview_moveto(new_fraction)
        self.update()

    def advance_practice(self):
        if self.current_line_index >= len(self.expected_note_lines):
            self.update_feedback("Score complete!", "blue")
            self.is_detecting_notes = False
            return

        line = self.expected_note_lines[self.current_line_index]
        current_measure = line[self.current_note_index]

        self.current_note_in_measure_index = self.current_note_in_measure_index + 1
        if self.current_note_in_measure_index >= len(current_measure):
            self.current_note_in_measure_index = 0
            self.current_note_index = self.current_note_index + 1

            if self.current_note_index >= len(line):
                self.current_line_index = self.current_line_index + 1
                self.current_note_index = 0
                self.scroll_line()

        if self.current_line_index < len(self.expected_note_lines):
            expected = self.get_current_expected_note()
            self.update_feedback("Next: " + expected, "black")
            if hasattr(self, 'expected_note_label'):
                self.expected_note_label.configure(text="Expected: " + expected)

    def advance_auto(self):
        if self.current_line_index >= len(self.expected_note_lines):
            self.update_feedback("Score complete!", "blue")
            self.is_scrolling = False
            return

        line = self.expected_note_lines[self.current_line_index]
        current_measure = line[self.current_note_index]

        self.current_note_in_measure_index = self.current_note_in_measure_index + 1
        if self.current_note_in_measure_index >= len(current_measure):
            self.current_note_in_measure_index = 0
            self.current_note_index = self.current_note_index + 1

            if self.current_note_index >= len(line):
                self.current_line_index = self.current_line_index + 1
                self.current_note_index = 0
                self.scroll_line()

        if self.current_line_index < len(self.expected_note_lines):
            expected = self.get_current_expected_note()
            self.update_feedback("Next: " + expected, "black")

    def auto_scroll(self):
        while self.is_scrolling:
            if self.current_line_index < len(self.expected_note_lines):
                line = self.expected_note_lines[self.current_line_index]
                if self.current_note_index < len(line):
                    measure = line[self.current_note_index]
                    if measure and self.current_note_in_measure_index < len(measure):
                        note, duration_beats = measure[self.current_note_in_measure_index]
                        interval = (duration_beats * 60) / (self.tempo * 0.8)
                        self.after(int(interval * 1000), self.advance_auto)
                        time.sleep(interval)
                        continue
            time.sleep(0.1)

    def update_feedback(self, message, color="black"):
        self.feedback_label.configure(text=message, text_color=color)

    def update_tempo(self):
        try:
            new_tempo = int(self.tempo_entry.get())
            self.tempo = new_tempo
            self.tempo_label.configure(text="Tempo: " + str(self.tempo))
            self._score_params["tempo"] = self.tempo
        except ValueError:
            pass

    def start_note_detection(self):
        if not self.is_detecting_notes:
            self.is_detecting_notes = True
            self.note_thread = threading.Thread(target=self.detect_notes_continuously, daemon=True)
            self.note_thread.start()

    def stop_note_detection(self):
        self.is_detecting_notes = False
        if self.note_thread and self.note_thread.is_alive():
            self.note_thread.join()

    def detect_notes_continuously(self):
        duration = 1
        while self.is_detecting_notes:
            audio, sr = record_audio(duration)
            if len(audio) == 0:
                continue
            fps, window_seconds = adjust_fps_and_window_by_user_tempo(self.tempo)
            frame_step = int(sr / fps)
            fft_window_size = int(sr * window_seconds)
            hanning_window = 0.5 * (1 - np.cos(np.linspace(0, 2 * np.pi, fft_window_size, False)))

            detected_notes = []
            for frame_start in range(0, len(audio), frame_step):
                frame_end = frame_start + fft_window_size
                if frame_end > len(audio):
                    break
                frame_audio = audio[frame_start:frame_end]
                if len(frame_audio) < fft_window_size:
                    frame_audio = np.pad(frame_audio, (0, fft_window_size - len(frame_audio)), mode='constant')
                fft = np.fft.rfft(frame_audio * hanning_window)
                magnitude = np.abs(fft)
                frequencies = np.fft.rfftfreq(len(frame_audio), 1 / sr)
                peak_index = np.argmax(magnitude)
                dominant_frequency = frequencies[peak_index]
                if dominant_frequency > 0:
                    note_number = int(round((np.log2(dominant_frequency / 440.0) * 12 + 69)))
                    from processing.audio_processing import number_to_note
                    note = number_to_note(note_number)
                    detected_notes.append(note)
            if detected_notes:
                common_note, _ = Counter(detected_notes).most_common(1)[0]
            else:
                common_note = "None"
            print("Detected note: " + common_note)

            if self.mode == "practice":
                expected = self.get_current_expected_note().split()[0]
                if hasattr(self, 'expected_note_label'):
                    self.after(0, self.expected_note_label.configure, {"text": "Expected: " + expected})
                    self.after(0, self.current_note_label.configure, {"text": "Current: " + common_note})
                if common_note == expected:
                    self.after(0, self.update_feedback, "Correct! " + common_note, "green")
                    self.after(0, self.advance_practice)
                else:
                    self.after(0, self.update_feedback, "Wrong: expected " + expected + ", got " + common_note, "red")
            elif self.mode == "main":
                expected = self.get_current_expected_note().split()[0]
                if common_note == expected:
                    self.after(0, self.update_feedback, "Correct! " + common_note, "green")
                else:
                    self.after(0, self.update_feedback, "Note: " + common_note + " (expected " + expected + ")", "red")
            elif self.mode == "performance":
                expected = self.get_current_expected_note().split()[0]
                if common_note == expected:
                    self.correct_notes = self.correct_notes + 1
                total_attempts = (self.current_line_index * sum(len(line) for line in self.expected_note_lines)
                                  + self.current_note_index + 1)
                accuracy = (self.correct_notes / total_attempts) * 100
                self.after(0, self.update_feedback, "Performance: Accuracy " + format(accuracy, ".1f") + "% (Note: " + common_note + ")", "black")
            time.sleep(0.1)

    def switch_mode(self, new_mode):
        params = self._score_params.copy()
        params["mode"] = new_mode
        self.destroy()
        new_scroller = MusicSheetScroller(**params)
        if new_scroller._score_params.get("master") is None:
            new_scroller.run()

    def run(self):
        if self._score_params.get("master") is None:
            self.mainloop()

