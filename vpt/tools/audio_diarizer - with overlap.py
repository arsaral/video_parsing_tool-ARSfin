# -*- coding: utf-8 -*-
"""
Created on Tue Jan 14 17:02:24 2025

@author: USER
"""

from resemblyzer import VoiceEncoder, preprocess_wav
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist
import numpy as np
import librosa

class DiarizationSegment:
    def __init__(self, start, end, speaker):
        self.start = start
        self.end = end
        self.speaker = speaker

class DiarizationOutput:
    def __init__(self, segments):
        self.segments = segments

class AudioDiarizer:
    def __init__(self):
        self._encoder = VoiceEncoder()
        print("Resemblyzer VoiceEncoder initialized.")

   
    def diarize(self, file_path: str, threshold: float = 0.65) -> DiarizationOutput:
        
        # Combine diarization segments, accounting for overlaps
def combine_segments_with_overlap(segments):
    combined_segments = []
    current_segment = segments[0]

    for segment in segments[1:]:
        if segment.speaker == current_segment.speaker:
            # Extend the current segment's end time if they overlap
            current_segment.end = max(current_segment.end, segment.end)
        else:
            # Check for overlap with the next speaker
            if segment.start < current_segment.end:
                # Adjust the current segment to end before the next starts
                current_segment.end = segment.start

            # Add the completed segment and start a new one
            combined_segments.append(current_segment)
            current_segment = segment

    # Add the last segment
    combined_segments.append(current_segment)
    return combined_segments


# Example usage
print("Diarization started.")
diarization_output = diarizer.diarize(audio_file, threshold=0.6)
print("Diarization completed.")

# # Print the original diarization segments
# print("\nOriginal Segments:")
# for segment in diarization_output.segments:
#     print(f"Start: {segment.start:.2f}s, End: {segment.end:.2f}s, Speaker: {segment.speaker}")

# # Combine segments while handling overlaps
# combined_output = combine_segments_with_overlap(diarization_output.segments)

# # Print the combined segments
# print("\nCombined Segments:")
# for segment in combined_output:
#     print(f"Start: {segment.start:.2f}s, End: {segment.end:.2f}s, Speaker: {segment.speaker}")  



# Example usage
if __name__ == "__main__":
    diarizer = AudioDiarizer()
    
    audio_file_path="C:/Users/USER/Desktop"
    audio_file = audio_file_path + "/" + "zzz.mp3" #+ "Recording.wav"
    
    audio_file_path="C:/ARStensorflow/00vbt/12PUNTO/downloadVideo/TED-İnanılmaz! Saraya Giden Emekli Derneği Başkanı Böyle Değişti"
    audio_file = audio_file_path + "/" + "xxx.wav"

    
    print("Diarization started.")
    #diarization_output = diarizer.diarize(audio_file)
    diarization_output = diarizer.diarize(audio_file, threshold=0.6)  # Try different thresholds like 0.6, 0.7, etc.
    #print(diarization_output)
    print("Diarization completed.")
    
    for segment in diarization_output.segments:
        print(f"Start: {segment.start:.2f}s, End: {segment.end:.2f}s, Speaker: {segment.speaker}")

    """
    
    
    Combined Segments:
Start: 0.00s, End: 42.00s, Speaker: Speaker 1
Start: 42.00s, End: 70.00s, Speaker: Speaker 2
Start: 70.00s, End: 84.75s, Speaker: Speaker 3
Start: 84.75s, End: 112.25s, Speaker: Speaker 2
Start: 112.25s, End: 118.25s, Speaker: Speaker 3
Start: 118.25s, End: 142.50s, Speaker: Speaker 2
Start: 142.50s, End: 148.25s, Speaker: Speaker 3
Start: 148.25s, End: 166.25s, Speaker: Speaker 2
Start: 166.25s, End: 283.50s, Speaker: Speaker 1
    """