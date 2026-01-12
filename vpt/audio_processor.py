from vpt.tools.audio_diarizer import AudioDiarizer
from vpt.tools.audio_transcriber import AudioTranscriber
from vpt.tools.transcript_labeler import TranscriptLabeler


class AudioProcessor:
    def __init__(self):
        self._transcriber = AudioTranscriber()
        self._diarizer = AudioDiarizer()
        self._transcript_labeler = TranscriptLabeler()

    def process_audio_from_file_path(self, audio_file_path: str):
        transcription = self._transcriber.transcribe(audio_file_path)
        
        
        diarization = self._diarizer.diarize(audio_file_path)
 
        labeled_transcription = self._transcript_labeler.label(transcription, diarization)
        
    
       # Updated format_segment function
        def format_segment(segment, segment_id):
            output = f"""ID: {segment_id} {segment.speaker}
Start: {segment.start:.2f}s, End: {segment.end:.2f}s
Text: {segment.text.strip()}"""
            return output

        # 20250120ARS MAIN OUTPUT OF LABELED TRANSCRIPTION SEGMENTS 
        print("\n\nOUTPUTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT")
        output_file_path="C:/Users/USER/Desktop"
        output_file_name = "test.txt"
        output_file = output_file_path + "/" + output_file_name
        # Save formatted segments to the file
        
        with open(output_file, "w", encoding="utf-8") as file:
            for idx, segment in enumerate(labeled_transcription.segments, start=1):
                formatted_segment = format_segment(segment, idx)
                file.write(formatted_segment + "\n\n")  # Write segment and add a blank line
                #print(formatted_segment)  # Optionally, print to console as well
        return labeled_transcription
