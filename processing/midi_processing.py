import mido
from processing.audio_processing import number_to_note

def extract_expected_notes_by_measure(midi_file_path):

    #This function extracts expected note names and their durations from a MIDI file.
    
    mid = mido.MidiFile(midi_file_path)
    ticks_per_beat = mid.ticks_per_beat
    beats_per_measure = 4
    
    # Look for a time_signature message in the first track.
    for msg in mid.tracks[0]:
        if msg.type == 'time_signature':
            beats_per_measure = msg.numerator
            break
            
    # Calculate the number of ticks in one measure.
    ticks_per_measure = ticks_per_beat * beats_per_measure

    # This dictionary will hold the notes for each measure.
    measure_notes = {}

    # Process each track in the MIDI file.
    for track in mid.tracks:
        tick_counter = 0
        active_notes = {} 
        
        # Process each message in the track.
        for msg in track:
            tick_counter = tick_counter + msg.time
            if msg.type == 'note_on' and msg.velocity > 0:
                active_notes[msg.note] = tick_counter
            
            elif msg.type == 'note_off' or (msg.type == 'note_on' and msg.velocity == 0):
                if msg.note in active_notes:
                    start_tick = active_notes[msg.note]
                    duration_ticks = tick_counter - start_tick
                    duration_beats = duration_ticks / ticks_per_beat
                    # Determine in which measure the note belongs.
                    measure_index = int(start_tick // ticks_per_measure)
                    
                    if measure_index not in measure_notes:
                        measure_notes[measure_index] = []
                    
                    note_name = number_to_note(msg.note)
                    measure_notes[measure_index].append((note_name, duration_beats))
                    
                    # Remove the note from active_notes since its duration has been recorded
                    del active_notes[msg.note]
                    
    # Create a list of measures sorted by measure index.
    sorted_measures = []
    sorted_keys = sorted(measure_notes.keys())
    for key in sorted_keys:
        sorted_measures.append(measure_notes[key])
    
    return sorted_measures
