from typing import List


class TranscriptionElement:
    """
    Base class representing a portion of the transcription.
    """
    def __init__(self, start: float, end: float, text: str):
        self.start = start
        self.end = end
        self.text = text

    def __repr__(self):
        return f"{self.text} ({self.start} - {self.end})"


class TranscriptionSegment(TranscriptionElement):
    """
    Represents a chunk of transcription that might contain multiple words
    (with punctuation) belonging to possibly more than one speaker.
    """
    pass


class TranscriptionWord(TranscriptionElement):
    """
    Represents a single token (word) from the transcription, usually
    stripped of punctuation.
    """
    pass


class TranscriptionOutput:
    """
    Captures the entire result from the transcription model.
    - segments: list of TranscriptionSegment objects (punctuated text)
    - words: list of TranscriptionWord objects (word-level timestamps)
    - full_text: the entire transcript as a single string
    """
    def __init__(self, segments: List[TranscriptionSegment],
                 words: List[TranscriptionWord],
                 full_text: str):
        self.segments = segments
        self.words = words
        self.full_text = full_text


class DiarizationSegment:
    """
    Represents one speaker-labeled time interval:
    - [start, end]: interval in seconds
    - speaker: string identifier for the speaker
    """
    def __init__(self, start: float, end: float, speaker: str):
        self.start = start
        self.end = end
        self.speaker = speaker

    def __repr__(self):
        return f"{self.speaker} ({self.start} - {self.end})"


class DiarizationOutput:
    """
    Captures the entire result from the diarization model as
    a list of speaker segments.
    """
    def __init__(self, segments: List[DiarizationSegment]):
        self.segments = segments


class LabeledTranscriptionWord(TranscriptionWord):
    """
    Word-level transcription that includes speaker information.
    """
    def __init__(self, start: float, end: float, text: str, speaker: str):
        super().__init__(start, end, text)
        self.speaker = speaker


class LabeledTranscriptionSegment(TranscriptionSegment):
    """
    Segment-level transcription that includes:
      - A sub-list of words (all presumably belonging to one speaker),
      - The speaker label,
      - Text with punctuation, preserved from the original.
    """
    def __init__(self,
                 start: float,
                 end: float,
                 text: str,
                 words: List[LabeledTranscriptionWord],
                 speaker: str):
        super().__init__(start, end, text)
        self.words = words
        self.speaker = speaker

    def __repr__(self):
        main_repr = super().__repr__()
        return f"{self.speaker}: {main_repr}"


class LabeledTranscriptionOutput:
    """
    The final labeled transcription output:
      - A list of LabeledTranscriptionSegment
      - A list of LabeledTranscriptionWord (same length/order as original words)
      - The (optionally) original or re-created full_text
    """
    def __init__(self,
                 segments: List[LabeledTranscriptionSegment],
                 words: List[LabeledTranscriptionWord],
                 full_text: str):
        self.segments = segments
        self.words = words
        self.full_text = full_text
