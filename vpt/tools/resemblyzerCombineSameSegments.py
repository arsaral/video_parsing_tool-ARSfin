# -*- coding: utf-8 -*-
"""
Created on Tue Jan 14 15:46:16 2025

@author: USER
"""

# Sample diarization output
diarization_output = [
    {"start": 0.00, "end": 1.50, "speaker": "SPEAKER_00"},
    {"start": 0.25, "end": 1.75, "speaker": "SPEAKER_00"},
    {"start": 0.50, "end": 2.00, "speaker": "SPEAKER_00"},
    {"start": 0.75, "end": 2.25, "speaker": "SPEAKER_00"},
    {"start": 1.00, "end": 2.50, "speaker": "SPEAKER_00"},
    {"start": 2.75, "end": 3.25, "speaker": "SPEAKER_00"},
    {"start": 3.00, "end": 3.50, "speaker": "SPEAKER_00"},
]

# Combine diarization segments
def combine_segments(diarization_output):
    combined_segments = []
    current_segment = diarization_output[0]

    for segment in diarization_output[1:]:
        if (
            segment["speaker"] == current_segment["speaker"]  # Same speaker
            and segment["start"] <= current_segment["end"]  # Overlapping/adjacent
        ):
            # Extend the current segment's end time
            current_segment["end"] = max(current_segment["end"], segment["end"])
        else:
            # Save the completed segment and start a new one
            combined_segments.append(current_segment)
            current_segment = segment

    # Add the last segment
    combined_segments.append(current_segment)
    return combined_segments


# Combine the diarization segments
combined_output = combine_segments(diarization_output)

# Display the result
for segment in combined_output:
    print(
        f"Start: {segment['start']:.2f}s, End: {segment['end']:.2f}s, Speaker: {segment['speaker']}"
    )