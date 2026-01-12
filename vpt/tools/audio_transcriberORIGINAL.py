from typing import BinaryIO, Literal

from openai import OpenAI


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
    ):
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
        return transcript
