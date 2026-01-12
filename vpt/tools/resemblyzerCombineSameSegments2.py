# Combine diarization segments
def combine_segments(segments):
    combined_segments = []
    current_segment = segments[0]

    for segment in segments[1:]:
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
    return combined_segments


print("Diarization started.")
# Perform diarization (you may need to adjust the threshold parameter)
diarization_output = diarizer.diarize(audio_file, threshold=0.6)
print("Diarization completed.")

# Print the diarization segments
for segment in diarization_output.segments:
    print(f"Start: {segment.start:.2f}s, End: {segment.end:.2f}s, Speaker: {segment.speaker}")

# Combine the diarization segments
combined_output = combine_segments(diarization_output.segments)

# Print the combined segments
print("\nCombined Segments:")
for segment in combined_output:
    print(f"Start: {segment.start:.2f}s, End: {segment.end:.2f}s, Speaker: {segment.speaker}")