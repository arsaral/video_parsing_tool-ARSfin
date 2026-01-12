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
        wav, sr = librosa.load(file_path, sr=None)
        print(f"Loaded audio with shape: {wav.shape} and sample rate: {sr}")
        
        wav = preprocess_wav(wav, source_sr=sr)

        # Split audio into short overlapping segments
        frame_step = 0.5  # seconds
        segment_duration = 1.5  # seconds
        segments = [
            wav[int(sr * start): int(sr * (start + segment_duration))]
            for start in np.arange(0, len(wav) / sr - segment_duration, frame_step)
        ]

        # Get speaker embeddings for each segment
        embeddings = np.array([self._encoder.embed_utterance(seg) for seg in segments])

        # Perform hierarchical clustering
        distances = pdist(embeddings, metric="cosine")
        
        # Ensure embeddings are 2D
        # if embeddings.ndim == 1:
        #     embeddings = embeddings.reshape(-1, 1)
        
        # # Calculate pairwise distances
        # distances = pdist(embeddings, metric="cosine")
        
        clustering = linkage(distances, method="average")
        labels = fcluster(clustering, threshold, criterion="distance")

        # Group segments into speaker labels
        diarization_segments = []
        for i, (start, label) in enumerate(zip(np.arange(0, len(wav) / sr - segment_duration, frame_step), labels)):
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
