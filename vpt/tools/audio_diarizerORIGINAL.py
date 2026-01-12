# -*- coding: utf-8 -*-
"""
Created on Tue Jan 14 17:02:24 2025

@author: USER
"""

from resemblyzer import VoiceEncoder, preprocess_wav
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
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
        
        # Combine diarization segments
        def combine_segments(segments):
            combined_segments = []
            current_segment = segments[0]

            for segment in segments[1:]:
                print(f"Start: {segment.start:.2f}s, End: {segment.end:.2f}s, Speaker: {segment.speaker}")
            
                if (
                    segment.speaker == current_segment.speaker  # Same speaker
                    and segment.start <= current_segment.end  # Overlapping/adjacent
                ):
                    # Extend the current segment's end time
                    current_segment.end = max(current_segment.end, segment.end)
                else:
                    # Save the completed segment and start a new one
                    combined_segments.append(current_segment)
                    current_segment = segment

            # Add the last segment
            combined_segments.append(current_segment)
            
            # Print the combined segments
            print("\nCombined Segments:")
            for segment in combined_segments:
                print(f"Start: {segment.start:.2f}s, End: {segment.end:.2f}s, Speaker: {segment.speaker}")
            
            return combined_segments
        
        # Load and preprocess the audio with a target sample rate of 16000
        print(f"Loading audio file: {file_path}")
        wav, sr = librosa.load(file_path, sr=15569)  # Resample to 16000
        print(f"Loaded audio with shape: {wav.shape} and sample rate: {sr}")
        
        wav = preprocess_wav(wav, source_sr=sr)
    
        # Segment the audio into overlapping chunks
        segment_duration = 1.5  # seconds<===========================
        frame_step = 0.25 #0.25  # seconds<===========================
    
        print(f"Total audio length (seconds): {len(wav) / sr}")
        print(f"Segment length: {segment_duration}")
        
        segments = [
            wav[int(sr * start): int(sr * (start + segment_duration))]
            for start in np.arange(0, len(wav) / sr - segment_duration, frame_step)
        ]
        print(f"Number of segments: {len(segments)}")
    
        # Get embeddings for each segment
        embeddings = np.array([self._encoder.embed_utterance(seg) for seg in segments])
        print(f"First few embeddings: {embeddings[:5]}")
        
        for i, embedding in enumerate(embeddings[:10]):  # Inspect first 10 embeddings
            print(f"Segment {i}: {embedding[:10]}")  # Print first 10 values of each embedding
    
        # Visualize embeddings (optional)
        from sklearn.decomposition import PCA
        pca = PCA(n_components=2) # <============================
        reduced_embeddings = pca.fit_transform(embeddings)
        
        # Plot the reduced embeddings
        plt.figure(figsize=(10, 8))
        plt.scatter(reduced_embeddings[:, 0], reduced_embeddings[:, 1], s=10, alpha=0.7, label="Embeddings")
        plt.title("PCA Visualization of Embeddings")
        plt.xlabel("Principal Component 1")
        plt.ylabel("Principal Component 2")
        plt.legend()
        plt.grid(True)
        plt.show()

        
        # Try clustering with KMeans or hierarchical clustering
        # For example, using KMeans for two speakers:
        from sklearn.cluster import KMeans
        kmeans = KMeans(n_clusters=3)   #<===========================
        labels = kmeans.fit_predict(embeddings)
    
        # Debugging: Check clustering results
        print(f"Clustering labels: {labels[:10]}")
    
        # Group segments into speaker labels
        diarization_segments = []
        for i, (start, label) in enumerate(zip(np.arange(0, len(wav) / sr - segment_duration, frame_step), labels)):
            diarization_segments.append(DiarizationSegment(start, start + segment_duration, f"Speaker {label + 1}"))
    
        # Combine the diarization segments
        combined_diarization_segments = combine_segments(diarization_segments)

        return DiarizationOutput(combined_diarization_segments)   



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
    
    #for segment in diarization_output.segments:
        #print(f"Start: {segment.start:.2f}s, End: {segment.end:.2f}s, Speaker: {segment.speaker}")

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