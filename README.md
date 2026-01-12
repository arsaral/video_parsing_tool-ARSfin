# Video Parsing Tool

A Python-based utility for parsing and analyzing videos. Provide a video URL, and this tool extracts key information such as:

- **Transcript**: Convert speech into text, formatted in a dialogue-like structure if multiple speakers are detected.
- **Key Frames**: Extract selected video frames based on content analysis.
- **LLM-Based Summary**: Generate concise summaries of the video using advanced language models.
- **Custom Features**: Extendable to support additional parsing needs, such as extracting visual elements or metadata.

## Features
- **Speech-to-Text**: High-accuracy transcription with speaker diarization.
- **Visual Analysis**: Capture significant frames based on content or events.
- **AI-Powered Summaries**: Summarize long videos into actionable insights.
- **Modular Design**: Easily integrate additional parsing functionality.

## Installation
```bash
git clone https://github.com/la6ki/video-parsing-tool.git
cd video-parsing-tool
pip install -r requirements.txt
```

## Environment Variables

To successfully run the code, make sure to set the following environment variables:

- **OPENAI_API_KEY**: Required for accessing OpenAI's APIs used in advanced language model features.
- **HUGGINGFACE_TOKEN**: Required for accessing Hugging Face services, such as speech transcription and diarization models.

## Usage

```python
from vpt.video_processor import VideoProcessor

processor = VideoProcessor()
result = processor.process_video_from_url("https://example.com/video.mp4")
for s in result.segments:
    print(f"{s.speaker}: {s.text} ({s.start} - {s.end})")

```

## Future Improvements
- Multi-language transcription support.
- Scene and object detection in frames.
- Metadata extraction for deeper insights.
