# -*- coding: utf-8 -*-
"""
Created on Sat Jan 25 19:40:49 2025

@author: USER
"""


# -*- coding: utf-8 -*-
"""
Created on Fri Jan 24 16:36:46 2025

@author: USER
"""

from typing import BinaryIO, Literal
import wave
import numpy as np

from openai import OpenAI

import sys
import os

# Add the parent directory of 'vpt' to the Python path

    
from vpt.models import TranscriptionSegment, TranscriptionWord, TranscriptionOutput


class AudioTranscriber:
    def __init__(self):
        self._open_ai_client = OpenAI()

    def _extract_transcript_from_file(
            self,
            audio_file: BinaryIO,
            model_name: str = 'whisper-1',
            response_format: Literal["json", "text", "srt", "verbose_json", "vtt"] = 'verbose_json',
            **kwargs,
    ) -> TranscriptionOutput:
        transcription = self._open_ai_client.audio.transcriptions.create(
            model=model_name,
            file=audio_file,
            response_format=response_format,
            timestamp_granularities=['segment', 'word'],
            **kwargs,
        )

        full_text = transcription.text
        segments = [TranscriptionSegment(s.start, s.end, s.text) for s in transcription.segments]
        words = [TranscriptionWord(w.start, w.end, w.word) for w in transcription.words]
        return TranscriptionOutput(segments, words, full_text)

    def transcribe(self, audio_file_path: str, **kwargs) -> TranscriptionOutput:
              
        with open(audio_file_path, 'rb') as f:
            transcript = self._extract_transcript_from_file(f, **kwargs)
            
        audio_file_path = self.add_silences_to_audio(audio_file_path, transcription_output)
        
        with open(audio_file_path, 'rb') as f2:
            transcript = self._extract_transcript_from_file(f2, **kwargs)
            
        return transcript

    def add_silences_to_audio(
            self,
            audio_file_path: str,
            transcription_output: TranscriptionOutput,
            silence_duration: float = 1.0,
    ) -> str:
        """
        Add silences between transcription segments in the audio file and save the new file.

        :param audio_file_path: Path to the original audio file.
        :param transcription_output: Transcription output containing segments.
        :param silence_duration: Duration of silence to add between segments (in seconds).
        :param output_file_path: Path to save the new audio file.
        """
        
        temp_dir = os.path.dirname(audio_file_path)
        wavfile_path = temp_dir + "output_file.wav"
        
        from pydub import AudioSegment

        # Load the audio file
        audio = AudioSegment.from_file(audio_file_path)
        
        # Convert to WAV with 16-bit PCM encoding
        audio = audio.set_frame_rate(16000).set_sample_width(2).set_channels(1)
        audio.export(wavfile_path, format="wav")

        # Open the audio file
        with wave.open(wavfile_path, "rb") as wf:
            sample_rate = wf.getframerate()
            num_channels = wf.getnchannels()
            sampwidth = wf.getsampwidth()
            audio_frames = wf.readframes(wf.getnframes())

        # Convert audio to numpy array for easier slicing
        audio_data = np.frombuffer(audio_frames, dtype=np.int16)

        # Process segments and add silences
        output_audio = []
        for i, segment in enumerate(transcription_output.segments):
            start_sample = int(segment.start * sample_rate)
            end_sample = int(segment.end * sample_rate)
            output_audio.append(audio_data[start_sample:end_sample])  # Add the segment

            # Add silence if not the last segment
            if i < len(transcription_output.segments) - 1:
                next_start = transcription_output.segments[i + 1].start
                gap_duration = max(next_start - segment.end, silence_duration)  # Ensure silence duration is maintained
                silence = self._generate_silence(gap_duration, sample_rate, num_channels)
                output_audio.append(silence)

        # Combine all segments and silences
        combined_audio = b''.join(output_audio)

        # Save the modified audio to a new file
        output_file_path = temp_dir + "output_with_silences.wav"
        with wave.open(output_file_path, "wb") as wf_out:
            wf_out.setnchannels(num_channels)
            wf_out.setsampwidth(sampwidth)
            wf_out.setframerate(sample_rate)
            wf_out.writeframes(combined_audio)

        print(f"New audio file with silences created: {output_file_path}")
        return output_file_path

    @staticmethod
    def _generate_silence(duration: float, sample_rate: int, num_channels: int) -> bytes:
        """Generate silence for a given duration (in seconds)."""
        num_samples = int(duration * sample_rate * num_channels)
        return np.zeros(num_samples, dtype=np.int16).tobytes()
    
if __name__ == "__main__":
    audio_transcriber = AudioTranscriber()

    # Path to the input audio file
    audio_file_path = "xxx.wav"

    # Transcribe the audio file
    transcription_output = audio_transcriber.transcribe(audio_file_path)

    # Add silences between transcription segments and save the new audio
    audio_transcriber.add_silences_to_audio(
        audio_file_path=audio_file_path,
        transcription_output=transcription_output,
        silence_duration=1.5,  # 1.5 seconds of silence between segments
    )
