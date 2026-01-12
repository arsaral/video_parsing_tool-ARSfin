# -*- coding: utf-8 -*-
"""
Created on Sat Jan 11 10:24:54 2025

pip install "nemo_toolkit[all]" torch

@author: USER
"""

import os
import torch
from nemo.collections.asr.models import ClusteringDiarizer
from vpt.models import DiarizationSegment, DiarizationOutput


class AudioDiarizer:
    def __init__(self):
        # Initialize the diarization model
        self._diarizer = ClusteringDiarizer(
            oracle_vad=False,  # Set to True if you already have VAD timestamps
            vad_model="vad_multilingual_marblenet",  # VAD model name
            speaker_model="titanet_large",  # Speaker embedding model
            cuda=True if torch.cuda.is_available() else False,
        )

    def diarize(self, file_path: str) -> DiarizationOutput:
        """
        Diarizes the input audio file and returns a DiarizationOutput object.
        """
        # Set file paths for diarization
        config = {
            "manifest_filepath": "input_manifest.json",  # Temporary manifest file
            "out_dir": "diarization_output",  # Directory for diarization results
        }
        os.makedirs(config["out_dir"], exist_ok=True)

        # Create a temporary manifest file for the input audio
        with open(config["manifest_filepath"], "w") as f:
            f.write(f'{{"audio_filepath": "{file_path}", "offset": 0, "duration": null, "label": "infer"}}\n')

        # Run the diarization pipeline
        self._diarizer.diarize(config)

        # Parse the diarization results
        rttm_file = os.path.join(config["out_dir"], "pred_rttms", "input_manifest.rttm")
        diarization_segments = self._parse_rttm(rttm_file)

        return DiarizationOutput(diarization_segments)

    @staticmethod
    def _parse_rttm(rttm_file: str):
        """
        Parses an RTTM file and returns a list of DiarizationSegment objects.
        """
        diarization_segments = []
        with open(rttm_file, "r") as f:
            for line in f:
                parts = line.strip().split()
                start_time = float(parts[3])
                duration = float(parts[4])
                end_time = start_time + duration
                speaker_id = parts[7]
                diarization_segments.append(DiarizationSegment(start_time, end_time, speaker_id))

        return diarization_segments


# Example usage
if __name__ == "__main__":
    diarizer = AudioDiarizer()
    
    audio_file_path="C:/ARStensorflow/00vbt/12PUNTO/downloadVideo/TED-İnanılmaz! Saraya Giden Emekli Derneği Başkanı Böyle Değişti"
    audio_file = "path_to_audio_file.wav"
    audio_file = audio_file_path + "/" + "İnanılmaz! Saraya Giden Emekli Derneği Başkanı Böyle Değişti_audio.mp3"
    output = diarizer.diarize(audio_file)

    # Print the diarization results
    for seg in output.segments:
        print(f"Start: {seg.start}, End: {seg.end}, Speaker: {seg.speaker}")