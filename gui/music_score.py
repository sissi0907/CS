class MusicScore:
    def __init__(self, name, image_path, midi_file, mode, tempo, display_height, line_measure_counts, beats_per_measure=4):
        """
        Parameters:
          name: The name of the score
          image_path: Path to the music sheet image
          midi_file: Path to the MIDI file
          mode: Mode to run ("practice", "main", or "performance")
          tempo: BPM for the score.
          display_height: Height of the canvas
          line_measure_counts: List of integers giving the number of measures per line
          beats_per_measure: Beats per measure
        """
        self.name = name
        self.image_path = image_path
        self.midi_file = midi_file
        self.mode = mode
        self.tempo = tempo
        self.display_height = display_height
        self.line_measure_counts = line_measure_counts
        self.beats_per_measure = beats_per_measure

class MusicScoreManager:
    def __init__(self):
        self.scores = []

    def add_score(self, score: MusicScore):
        self.scores.append(score)

    def get_scores(self):
        return self.scores
