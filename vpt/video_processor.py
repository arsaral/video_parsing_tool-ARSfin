import os
import re
import subprocess
import tempfile
from typing import Union, Tuple

from yt_dlp import YoutubeDL

from vpt.audio_processor import AudioProcessor


class VideoProcessor:
    def __init__(self):
        self._audio_parser = AudioProcessor()

    @staticmethod
    def _download_video_from_url(
            url: str,
            save_dir_path: str,
            fn_template: str = '%(title)s.%(ext)s',
            video_file_extension: str = 'mp4',
            audio_file_extension: str = 'mp3',
            download_audio: bool = True,
            **kwargs,
    ) -> Tuple[Union[str, None], Union[str, None]]:
        video_file_name = None

        def _progress_hook(status):
            nonlocal video_file_name
            if status['status'] == 'finished':
                video_file_name = os.path.basename(status['filename'])

        outtmpl = os.path.join(save_dir_path, fn_template)
        ydl_opts = {
            'format': 'bestvideo+bestaudio/best',
            'merge_output_format': video_file_extension,
            'outtmpl': outtmpl,
            'progress_hooks': [_progress_hook],
            **kwargs,
        }
        with YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        if video_file_name is None:
            return None, None

        downloaded_filename_components = [c for c in video_file_name.split('.') if not re.match(r'^f\d+$', c)]
        downloaded_filename_components[-1] = video_file_extension
        video_file_name = '.'.join(downloaded_filename_components)
        video_file_path = os.path.join(save_dir_path, video_file_name)

        if not download_audio:
            return video_file_path, None

        audio_file_name = video_file_name.replace(f'.{video_file_extension}', f'.{audio_file_extension}')
        audio_file_path = os.path.join(save_dir_path, audio_file_name)
        command = [
            "ffmpeg",
            "-i", video_file_path,
            "-vn",
            "-acodec", 'mp3',
            audio_file_path
        ]
        subprocess.run(command, check=True)

        return video_file_path, audio_file_path

    def process_video_from_url(self, video_url: str):
        with tempfile.TemporaryDirectory() as temp_dir:
            video_file_path, audio_file_path = self._download_video_from_url(video_url, temp_dir)
            transcription = self._audio_parser.process_audio_from_file_path(audio_file_path)

        # Needs more processing, for now just return the partially processed state
        return transcription
