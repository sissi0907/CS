import tkinter as tk
import customtkinter as ctk
from tkinter import filedialog
from gui.music_score import MusicScore
from gui.score_scroller import MusicSheetScroller
from gui.import_score import ImportScoreWindow

class MusicLibraryGUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Music App Library")
        self.geometry("600x500")

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Create a frame for search and import controls.
        self.control_frame = ctk.CTkFrame(self)
        self.control_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        
        # Create the search entry 
        self.search_entry = ctk.CTkEntry(self.control_frame, placeholder_text="Search score by name")
        self.search_entry.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        
        # Create the search button.
        self.search_button = ctk.CTkButton(self.control_frame, text="Search", command=self.search_scores)
        self.search_button.grid(row=0, column=1, padx=5, pady=5)
        
        # Create the import button.
        self.import_button = ctk.CTkButton(self.control_frame, text="Import Score", command=self.open_import_window)
        self.import_button.grid(row=0, column=2, padx=5, pady=5)
        
        self.control_frame.grid_columnconfigure(0, weight=1)
        
        # Create a scrollable frame for the score library
        self.library_frame = ctk.CTkScrollableFrame(self, width=500, height=300)
        self.library_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        
        # Load all scores
        self.all_scores = self.load_scores()
        self.displayed_scores = self.all_scores.copy()
        self.update_score_list()

    def load_scores(self):
        score1 = MusicScore(
            name="Twinkle Twinkle Little Star",
            image_path="Twinkle.png",
            midi_file="score.mid",
            mode="main",
            tempo=90,
            display_height=300,
            line_measure_counts=[7, 5, 4, 2],
            beats_per_measure=4
        )
        score2 = MusicScore(
            name="Jingle Bells",
            image_path="Jingle_Bells.jpg",
            midi_file="Jingle_Bells.mid",
            mode="main",
            tempo=80,
            display_height=300,
            line_measure_counts=[10, 10, 10, 7],
            beats_per_measure=4
        )
        score3 = MusicScore(
            name="Flicker",
            image_path="Flicker.jpg",
            midi_file="Flicker.mid",
            mode="main",
            tempo=80,
            display_height=300,
            line_measure_counts=[10, 10, 10, 7],
            beats_per_measure=4
        )
        return [score1, score2, score3]

    def update_score_list(self):
        # Refresh the displayed list of scores
        for widget in self.library_frame.winfo_children():
            widget.destroy()
        
        # Create a button for each score and place it on a new row
        row_index = 0
        for score in self.displayed_scores:
            open_command = self.create_open_score_command(score)
            score_button = ctk.CTkButton(self.library_frame, text=score.name,
                                         command=open_command, width = 500)
            score_button.grid(row=row_index, column=0, padx=30, pady=5, sticky="ew", columnspan = 2)
            row_index = row_index + 1

    def create_open_score_command(self, score):
        # Return a function that will open the score when called
        def open_score_command():
            self.open_score(score)
        return open_score_command

    def search_scores(self):
        # Filter scores based on the search input.
        search_term = self.search_entry.get().lower()
        self.displayed_scores = []
        for score in self.all_scores:
            if search_term in score.name.lower():
                self.displayed_scores.append(score)
        self.update_score_list()

    def open_import_window(self):
        # Open a new window for importing a new score.
        ImportScoreWindow(self)

    def add_new_score(self, new_score):
        # Add a new score to the list and refresh the library display.
        self.all_scores.append(new_score)
        self.displayed_scores.append(new_score)
        self.update_score_list()

    def open_score(self, score):
        # Open a new MusicSheetScroller window for the selected score.
        new_window = MusicSheetScroller(
            image_path=score.image_path,
            midi_file=score.midi_file,
            mode=score.mode,
            tempo=score.tempo,
            display_height=score.display_height,
            line_measure_counts=score.line_measure_counts,
            beats_per_measure=score.beats_per_measure,
            master=self
        )
        new_window.focus()


