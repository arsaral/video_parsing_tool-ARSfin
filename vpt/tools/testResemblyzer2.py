# -*- coding: utf-8 -*-
"""
Created on Sat Jan 11 11:26:26 2025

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

    def diarize(self, file_path: str, threshold: float = 0.75) -> DiarizationOutput:
        # Load and preprocess the audio
        print(f"Loading audio file: {file_path}")
        wav, sr = librosa.load(file_path, sr=16000)
        print(f"Loaded audio with shape: {wav.shape} and sample rate: {sr}")
        
        wav = preprocess_wav(wav, source_sr=sr)
  
        # Split audio into short overlapping segments
        frame_step = 0.5  # seconds
        segment_duration = 1.5  # seconds
        
        # Debugging print statements
        print(f"Total audio length (seconds): {len(wav) / sr}")
        print(f"Segment length: {segment_duration}")
        
        segments = [
            wav[int(sr * start): int(sr * (start + segment_duration))]
            for start in np.arange(0, len(wav) / sr - segment_duration, frame_step)
        ]

        # Print the total number of segments created
        print(f"Total segments created: {len(segments)}")
        # Remove silent or invalid segments
        valid_segments = [seg for seg in segments if np.any(seg)]
        # Print the number of valid (non-silent) segments
        print(f"Valid segments (non-silent): {len(valid_segments)}")

        # Debugging print statements
        print(f"Number of segments: {len(segments)}")
    
        # Get speaker embeddings for each segment
        embeddings = np.array([self._encoder.embed_utterance(seg) for seg in segments])

        # Perform hierarchical clustering
        distances = pdist(embeddings, metric="cosine")
        
        # Debugging print statements
        print(f"First few distances: {distances[:5]}")
    
        
        clustering = linkage(distances, method="average")
        labels = fcluster(clustering, threshold, criterion="distance")
        
        # Debugging print statements
        print(f"Clustering labels: {labels[:10]}")
    

        # # Group segments into speaker labels
        # diarization_segments = []
        # for i, (start, label) in enumerate(zip(np.arange(0, len(wav) / sr - segment_duration, frame_step), labels)):
        #     diarization_segments.append(DiarizationSegment(start, start + segment_duration, f"Speaker {label}"))

        # return DiarizationOutput(diarization_segments)
    
    # Group segments into speaker labels
        diarization_segments = []
        start_times = np.arange(0, len(wav) / sr - segment_duration + frame_step, frame_step)  # Start times for each segment
        for i, (start, label) in enumerate(zip(start_times, labels)):
            diarization_segments.append(DiarizationSegment(start, start + segment_duration, f"Speaker {label}"))
        
        return DiarizationOutput(diarization_segments)

# Example usage
if __name__ == "__main__":
    diarizer = AudioDiarizer()
    
    audio_file_path="C:/Users/USER/Desktop"
    audio_file = audio_file_path + "/" + "zzz.wav" #+ "Recording.wav"
    
    print("Diarization started.")
    diarization_output = diarizer.diarize(audio_file)
    print(diarization_output)
    print("Diarization completed.")
    
    for segment in diarization_output.segments:
        print(f"Start: {segment.start:.2f}s, End: {segment.end:.2f}s, Speaker: {segment.speaker}")
