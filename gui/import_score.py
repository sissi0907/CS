import tkinter as tk
import customtkinter as ctk
from tkinter import filedialog
from gui.music_score import MusicScore

class ImportScoreWindow(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Import New Score")
        self.geometry("400x400")
        self.master = master  

        # Create a label for the score name and an entry field
        self.name_label = ctk.CTkLabel(self, text="Score Name:")
        self.name_label.grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.name_entry = ctk.CTkEntry(self)
        self.name_entry.grid(row=0, column=1, padx=10, pady=5, sticky="ew")
        
        # Create a label and button for selecting the MIDI file
        self.midi_label = ctk.CTkLabel(self, text="Select MIDI File:")
        self.midi_label.grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.midi_button = ctk.CTkButton(self, text="Browse", command=self.browse_midi)
        self.midi_button.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
        self.midi_path = ""
        
        # Create a label and button for selecting the image file
        self.image_label = ctk.CTkLabel(self, text="Select Image File:")
        self.image_label.grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.image_button = ctk.CTkButton(self, text="Browse", command=self.browse_image)
        self.image_button.grid(row=2, column=1, padx=10, pady=5, sticky="ew")
        self.image_path = ""
        
        # Create a label and entry for the tempo
        self.tempo_label = ctk.CTkLabel(self, text="Tempo:")
        self.tempo_label.grid(row=3, column=0, padx=10, pady=5, sticky="w")
        self.tempo_entry = ctk.CTkEntry(self)
        self.tempo_entry.grid(row=3, column=1, padx=10, pady=5, sticky="ew")
        
        # Create a label and entry for the measures per line
        self.measures_label = ctk.CTkLabel(self, text="Measures per Line (comma-separated):")
        self.measures_label.grid(row=4, column=0, padx=10, pady=5, sticky="w")
        self.measures_entry = ctk.CTkEntry(self)
        self.measures_entry.grid(row=4, column=1, padx=10, pady=5, sticky="ew")
        
        # Create the Import button that will save the new score and close the window
        self.import_button = ctk.CTkButton(self, text="Import", command=self.import_score)
        self.import_button.grid(row=5, column=0, columnspan=2, padx=10, pady=10)
    
        self.grid_columnconfigure(1, weight=1)

    def browse_midi(self):
        # Open a file dialog to select a MIDI file.
        file_path = filedialog.askopenfilename(filetypes=[("MIDI files", "*.mid")])
        if file_path:
            self.midi_path = file_path

    def browse_image(self):
        # Open a file dialog to select an image file
        file_path = filedialog.askopenfilename(
            filetypes=[
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg"),
                ("JPEG files", "*.jpeg")
            ]
        )
        if file_path:
            self.image_path = file_path

    def import_score(self):
        # Check inputs, create a new score, add it to the library, and close the window
        name = self.name_entry.get()
        if (not name) or (not self.midi_path) or (not self.image_path):
            print("Error: Some required fields are missing.")
            return
        
        # Check the tempo entry
        tempo_input = self.tempo_entry.get()
        if tempo_input:
            if tempo_input.isdigit():
                tempo = int(tempo_input)
            else:
                print("Error: Tempo must be a valid number.")
                return
        else:
            tempo = 120
        
        # Check the measures per line entry
        measures_input = self.measures_entry.get()
        if measures_input:
            measures_list = measures_input.split(",")
            valid_measures = True
            measures = []
            for item in measures_list:
                item_stripped = item.strip()
                if item_stripped.isdigit():
                    measures.append(int(item_stripped))
                else:
                    valid_measures = False
                    break
            if not valid_measures:
                print("Error: Measures per line must be a comma separated list of numbers.")
                return
        else:
            measures = [4, 4, 4]

        # Create a new MusicScore with the collected information
        new_score = MusicScore(
            name=name,
            image_path=self.image_path,
            midi_file=self.midi_path,
            mode="main",  # Default mode is "main"
            tempo=tempo,
            display_height=300,
            line_measure_counts=measures,
            beats_per_measure=4
        )
        
        # Add the new score to the main GUI's score list2t5d9
        self.master.add_new_score(new_score)
        print("New score imported successfully.")
        self.destroy()
