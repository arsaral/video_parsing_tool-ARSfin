from typing import List, Optional, Tuple, Union

from vpt.models import *

import sys
import re


class TranscriptLabeler:
    """
    Combines TranscriptionOutput and DiarizationOutput to produce
    a LabeledTranscriptionOutput that includes speaker-labeled words
    and segments.
    """

    def _find_nearest_speaker_for_word(
            self,
            word: TranscriptionWord,
            diar_segments: List[DiarizationSegment],
    ) -> str:
        """
        If no overlap was found for a word, this method finds the diarization segment
        closest in time to that word (based on midpoint distance) and returns the
        corresponding speaker. If no segments exist, returns "Unknown".
        """
        if not diar_segments:
            return "Unknown"

        # We'll measure distance based on the midpoint of the word vs.
        # the midpoint of each diarization segment.
        word_center = (word.start + word.end) / 2.0
        nearest_speaker = "Unknown"
        min_distance = float('inf')

        for seg in diar_segments:
            seg_center = (seg.start + seg.end) / 2.0
            dist = abs(word_center - seg_center)
            if dist < min_distance:
                min_distance = dist
                nearest_speaker = seg.speaker

        return nearest_speaker

    @staticmethod
    def _time_overlap(a: Tuple[float, float], b: Tuple[float, float]) -> float:
        """
        Returns the amount of overlap between two intervals a and b.
        Each interval is a (start, end) tuple.
        """
        start_a, end_a = a
        if start_a == end_a:
            end_a += 0.1

        start_b, end_b = b
        if start_b == end_b:
            end_b += 0.1

        overlap_start = max(start_a, start_b)
        overlap_end = min(end_a, end_b)

        overlap = overlap_end - overlap_start

        return max(0.0, overlap)
    

    def _find_transc_for_word(
            self,
            w: TranscriptionWord,
            transc_segments: List[TranscriptionSegment]
        ) -> TranscriptionSegment:  # Optional since a match might not be found
        
        word_interval = (w.start, w.end)
                
        for i, segment in enumerate(transc_segments):
            segment_interval = (segment.start, segment.end)
            
            # Check for time overlap
            overlap = self._time_overlap(word_interval, segment_interval)
            if overlap > 0:
                 return segment  # Return the first matching segment
        
        # If no matching segment is found
        print("No matching transcription segment found.")
        return None
        
            
    def _find_speaker_for_word(
            self,
            word: TranscriptionWord,
            diar_segments: List[DiarizationSegment]
    ) -> str:
        """
        Given one word and the list of diarization segments,
        return the speaker with the best overlap. If no overlap,
        return a default or empty speaker label (e.g., "Unknown").
        """
        word_interval = (word.start, word.end)
        best_speaker = "Unknown"
        best_overlap = 0.0
        
        for seg in diar_segments:
            seg_interval = (seg.start, seg.end)
            overlap = self._time_overlap(word_interval, seg_interval)
            
            if overlap > best_overlap:
                best_overlap = overlap
                best_speaker = seg.speaker

        if best_speaker != "Unknown":
            return best_speaker

        return self._find_nearest_speaker_for_word(word, diar_segments)
    def _prelabel_words(
            self,
            words: List[TranscriptionWord],
            diar_segments: List[DiarizationSegment]
    ) -> List[LabeledTranscriptionWord]:
        """
        Assigns a speaker to each TranscriptionWord by finding which
        diarization segment best matches the word's [start, end] interval.

        If a word overlaps multiple diarization segments, pick the one
        with the largest overlap or earliest overlap.
        """
        labeled = []
        for w in words:
            speaker = self._find_speaker_for_word(w, diar_segments)

            labeled_word = LabeledTranscriptionWord(
                start=w.start,
                end=w.end,
                text=w.text,
                speaker=speaker
            )
            labeled.append(labeled_word)
        return labeled
    
    def _label_words(
            self,
            words: List[TranscriptionWord],
            transc_segments: List[TranscriptionSegment],
            diar_segments: List[DiarizationSegment]
    ) -> List[LabeledTranscriptionWord]:

        """
        Corrects prelabeled words
        
        """
        
        labeled = []
        
        # 1) Label each word with the correct speaker
        labeled_words = self._prelabel_words(   
            words,
            diar_segments
        )
        
        words = list(labeled_words)  #LabeledTranscriptionWord
        i=0
        computed_prev_speaker =""
        
        while i < len(words):
            print(f"\n_labeled_words i={i}")
            if i==0 or i==len(words)-2 or i==len(words)-1:
                speaker = words[i].speaker
                labeled_word = LabeledTranscriptionWord(
                    start=words[i].start,
                    end=words[i].end,
                    text=words[i].text,
                    speaker=speaker
                )
                labeled.append(labeled_word)
                
            if i>0 and i < len(words) - 3:
                
                #print("llllllllllllll_label_wordsllllllllllllllll")
                transc_prev = self. _find_transc_for_word(words[i-1],  transc_segments)
                transc = self._find_transc_for_word(words[i], transc_segments)
                transc_next= self._find_transc_for_word(words[i+1],  transc_segments)
                         
                if computed_prev_speaker != "":
                    speaker_prev = computed_prev_speaker
                else: 
                    speaker_prev = words[i-1].speaker
                speaker = words[i].speaker
                speaker_next = words[i+1].speaker

                print(f"{i-1} = {words[i-1].text}----------transc text={transc_prev.text} speaker_prev={speaker_prev}")
                print(f"{i} = {words[i].text}              transc text={transc.text}  speaker={speaker}")
                print(f"{i+1} = {words[i+1].text}          transc text={transc_next.text} speaker_next={speaker_next}")
                #print(f"11111>>>>>{words[i-2].speaker} speaker_prev={speaker_prev} speaker={speaker} speaker_next={speaker_next} {words[i+2].speaker} ")
                print(f"11111>>>>>speaker_prev={speaker_prev} speaker={speaker} speaker_next={speaker_next}")

                
                if speaker != speaker_prev and  speaker == speaker_next:
                    print(f"speaker != speaker_prev == speaker_next ")
                    if transc == transc_prev and transc != transc_next:
                        print(f" transc == transc_prev trans SAME CHANGE SP-1 = SP  pppppp"+ "ARSSSS1111")
                        speaker = speaker_prev 
                    if transc != transc_prev and transc == transc_next:
                         print(f" transc == transc_prev trans SAME CHANGE SP-1 = SP  pppppp"+ "ARSSSS2222")
                         speaker = speaker_next 
                    if transc == transc_prev and transc == transc_next:
                         print(f" transc == transc_prev trans SAME CHANGE SP-1 = SP  pppppp" + "ARSSSS33333")
                         speaker = speaker_prev
                
                elif speaker == speaker_prev and  speaker != speaker_next: 
                    print(f"speaker == speaker_prev != speaker_next ")
                    if transc != transc_prev and transc == transc_next:
                       print(f"  transc != transc_prev and transc == transc_next SP =SP + 1 qqqqqqqqqqqqq"+ "ARSbbbbbbb")
                       speaker = speaker_next 
                    if transc == transc_prev and transc != transc_next:
                       print(f"  transc !== transc_next SP !=SP - 1 qqqqqqqqqqqqq"+ "ARScccccccc")
                       speaker = speaker_prev 
                    if transc == transc_prev and transc == transc_next:
                       print(f"  transc !== transc_next SP !=SP - 1 qqqqqqqqqqqqq"+ "ARSc2c2c2c2c2")
                       speaker = speaker_prev 
               
                elif speaker == speaker_prev and  speaker == speaker_next: 
                    print(f"speaker == speaker_prev == speaker_next ")
                    print(f"0000>>>>>speaker_prev={speaker_prev} speaker={speaker} speaker_next={speaker_next}")
                    print(f"000{speaker}")
                    if transc != transc_prev and transc == transc_next:
                       print(f"  transc != transc_prev and transc == transc_next SP =SP + 1 rrrrrrrr" + "ARSddddddddd")
                       speaker = words[i+2].speaker 
                    if transc == transc_prev and transc != transc_next:
                       print(f"  transc == transc_prev and transc !== transc_next SP !=SP + 1 rrrrrrrr"+ "ARSeeeeeeeeeeee")
                       speaker = speaker_prev  #
                    if transc == transc_prev and transc == transc_next:
                       print(f" transc == transc_prev and transc == transc_next SP !=SP - 1 rrrrrrrr"+ "ARSc2c2c2c2c2")
                       if words[i+2].speaker is not None: 
                           speaker = speaker_prev
                       else:
                           speaker = speaker.prev
                       
                elif speaker != speaker_prev and  speaker != speaker_next:
                      print(f"speaker != speaker_prev != speaker_next ") 
                      if transc != transc_prev and transc == transc_next:
                         print(f"  transc != transc_prev and transc == transc_next SP =SP + 1 sssssssssss"+ "ARSbbbbbbb")
                         speaker = speaker_next 
                      if transc == transc_prev and transc != transc_next:
                         print(f"  transc == transc_prev and transc != transc_next SP !=SP - 1 sssssssssss"+ "ARScccccccc")
                         speaker = speaker_prev 
                      if transc == transc_prev and transc == transc_next:
                         print(f" transc == transc_prev and transc == transc_next SP !=SP - 1 sssssssssss"+ "ARSc2c2c2c2c2")
                         speaker = speaker_prev
                
                print(f"22222>>>>>speaker_prev={speaker_prev} speaker={speaker} speaker_next={speaker_next}")
        
                computed_prev_speaker = speaker
                labeled_word = LabeledTranscriptionWord(
                     start=words[i].start,
                     end=words[i].end,
                     text=words[i].text,
                     speaker=speaker
                )
                labeled.append(labeled_word) 
                
            i=i+1      
       
        print("transcriptssssssssssssssssssssssssss")
        for segment in transc_segments:
            print(f"start={segment.start} end={segment.end} text={segment.text}")
        
                
        #sys.exit()
        return labeled    

    def _create_labeled_segments(
            self,
            segments: List[TranscriptionSegment],
            labeled_words: List[LabeledTranscriptionWord]
    ) -> List[LabeledTranscriptionSegment]:
        """
        Subdivides each TranscriptionSegment by speaker changes and
        preserves punctuation by referencing the original segment text.

        For each TranscriptionSegment:
          - Gather the labeled words that fall into the time range.
          - Group consecutive words by speaker to form sub-segments.
          - Use a substring matching approach to preserve punctuation in text.
        """
        # We'll gather results here
        labeled_segments: List[LabeledTranscriptionSegment] = []

        # Index all words by time to speed up searching for words in each segment
        # (Simple approach: we just filter by [start, end])
        for seg in segments:
            seg_start, seg_end = seg.start, seg.end

            # Collect words that lie within [seg_start, seg_end]
            segment_words = [
                w for w in labeled_words
                if w.start >= seg_start and w.end <= seg_end
            ]

            if not segment_words:
                continue
                # raise ValueError 20240103ARS

            # Split these words into speaker-homogeneous sub-chunks
            sub_segments = self._split_segment_by_speaker(seg, segment_words)

            # Append them to our labeled_segments
            labeled_segments.extend(sub_segments)

        return labeled_segments

    def _split_segment_by_speaker(
            self,
            original_segment: TranscriptionSegment,
            segment_words: List[LabeledTranscriptionWord],
    ) -> List[LabeledTranscriptionSegment]:
        
        """
        Given one original TranscriptionSegment and the LabeledTranscriptionWord list
        that lies within its time boundaries, subdivide them by speaker changes
        and preserve punctuation from the original segment text.
        """
        # 1) Group consecutive labeled_words by speaker
        grouped_word_lists = self._group_by_speaker(segment_words)

        # 2) For each group, figure out the sub-segment text using a substring
        #    slicing approach on the original segment text.
        sub_segments: List[LabeledTranscriptionSegment] = []
        current_position = 0  # pointer into original_segment.text

        for i, word_group in enumerate(grouped_word_lists):
            # The speaker for this sub-segment
            speaker = word_group[0].speaker  # all the same in the group

            # We'll find the earliest start time and the latest end time
            start_time = min(w.start for w in word_group)
            end_time = max(w.end for w in word_group)

            # The sub-segment text is from the first word's match in
            # original_segment.text up through the last word in the group.
            next_word_group = None
            try:
                next_word_group = grouped_word_lists[i + 1]
            except IndexError:
                pass

            sub_segment_text, next_position = self._slice_subsegment_text(
                original_text=original_segment.text,
                start_idx=current_position,
                word_group=word_group,
                next_word_group=next_word_group,
            )

            # Create the labeled sub-segment
            labeled_subseg = LabeledTranscriptionSegment(
                start=start_time,
                end=end_time,
                text=sub_segment_text,
                words=word_group,
                speaker=speaker
            )
            sub_segments.append(labeled_subseg)

            # Advance our pointer. This ensures that the next group will continue
            # searching the original text from 'next_position'.
            current_position = next_position

        return sub_segments

    def _group_by_speaker(
            self,
            sorted_words: List[LabeledTranscriptionWord]
    ) -> List[List[LabeledTranscriptionWord]]:
        """
        Given a time-sorted list of words, group consecutive words that share the same speaker.
        Returns a list of 'word lists.' Each sub-list has the same speaker.
        """
        grouped: List[List[LabeledTranscriptionWord]] = []
        current_group: List[LabeledTranscriptionWord] = [sorted_words[0]]

        for i in range(1, len(sorted_words)):
            current_word = sorted_words[i]
            previous_word = sorted_words[i - 1]

            if current_word.speaker == previous_word.speaker:
                # same speaker -> keep in the same group
                current_group.append(current_word)
            else:
                # speaker changed -> start a new group
                grouped.append(current_group)
                current_group = [current_word]

        # add the last group
        if current_group:
            grouped.append(current_group)

        return grouped

    def _slice_subsegment_text(
            self,
            original_text: str,
            start_idx: int,
            word_group: List[LabeledTranscriptionWord],
            next_word_group: Union[List[LabeledTranscriptionWord], None],
    ) -> Tuple[str, int]:
        """
        Returns a tuple of (sub_segment_text, next_position).
        The `sub_segment_text` is all text from start_idx in `original_text`
        up through the last labeled word in `word_group`, inclusive of punctuation/spaces.

        We'll find each word in `word_group` (in order) and note the substring bounds
        so we can preserve punctuation. Then we return the substring from
        start_idx up through the end of the last matched word.

        For simplicity, we assume word_group is sorted by time (thus also by natural order).
        """

        # We'll keep track of the highest match position in the text for these words.
        # That is, once we find a word in the original text at index [match_start, match_end),
        # we set sub_segment_bound = match_end. We'll keep going for each word in the group,
        # so we end up at the largest match_end among them.
        sub_segment_bound = start_idx

        # We'll do a naive left-to-right search for each word's text
        search_position = start_idx

        for labeled_word in word_group:
            word_text = labeled_word.text.strip()

            # (1) Find this word in the original text, searching from search_position forward
            match_start = original_text.find(word_text, search_position)

            if match_start == -1:
                continue
                # raise ValueError

            match_end = match_start + len(word_text)

            # (2) Update sub_segment_bound
            sub_segment_bound = max(sub_segment_bound, match_end)

            # (3) Advance search_position to match_end
            search_position = match_end

        if next_word_group is not None:
            next_word_group_pos = original_text.find(next_word_group[0].text.strip(), search_position)
        else:
            next_word_group_pos = len(original_text)
        sub_segment_bound = max(sub_segment_bound, next_word_group_pos)

        sub_segment_text = original_text[start_idx:sub_segment_bound].strip()

        return sub_segment_text, sub_segment_bound

    def label(self,
              transcription_output: TranscriptionOutput,
              diarization_output: DiarizationOutput
              ) -> LabeledTranscriptionOutput:
        """
        Public API to label the transcription output using diarization data.
        Returns a LabeledTranscriptionOutput.
        """
        # 1) Label each word with the correct speaker
        labeled_words = self._label_words(
            transcription_output.words,
            transcription_output.segments,
            diarization_output.segments
        )

        # 2) Create labeled segments, preserving punctuation from the original text
        labeled_segments = self._create_labeled_segments(
            transcription_output.segments,
            labeled_words
        )

        # Return new labeled output
        return LabeledTranscriptionOutput(
            segments=labeled_segments,
            words=labeled_words,
            full_text=transcription_output.full_text
        )
