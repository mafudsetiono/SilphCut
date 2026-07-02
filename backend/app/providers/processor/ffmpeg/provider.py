import os
import re
import json
import uuid
import time
import subprocess
import logging
from typing import Optional, Any, Dict, List, Tuple
import imageio_ffmpeg

from ....contracts.providers import MediaProcessorContract
from ....core.exceptions import ProviderError, ValidationError
from ....domain.models import Video, Audio, MediaBundle, MediaInfo, ProcessingMetrics, SilenceInterval, KeyFrame
from ....domain.value_objects import Duration, Resolution, FrameRate
from ....domain.assets import Asset, AudioAsset, ImageAsset
from ....pipeline.context import PipelineContext
from ....storage.manager import AssetManager
from ....storage.providers import LocalStorageProvider
from ....storage.registry import InMemoryAssetRegistry

logger = logging.getLogger(__name__)

class FFmpegMediaProcessorProvider(MediaProcessorContract):
    def __init__(self, asset_manager: Optional[AssetManager] = None):
        self.asset_manager = asset_manager or AssetManager(LocalStorageProvider("storage"), InMemoryAssetRegistry())
        self.ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    def initialize(self) -> None:
        pass

    def validate(self) -> bool:
        return os.path.exists(self.ffmpeg_exe)

    def health_check(self) -> bool:
        return self.validate()

    def shutdown(self) -> None:
        pass

    def _run_command(self, cmd: List[str]) -> Tuple[str, str]:
        try:
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            return result.stdout, result.stderr
        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg command failed: {' '.join(cmd)}")
            logger.error(f"Stderr: {e.stderr}")
            raise ProviderError(f"FFmpeg process failed: {e.stderr}")

    def process_media(self, video: Video, context: PipelineContext) -> MediaBundle:
        job_id = context.job.id if context and context.job else str(uuid.uuid4())
        metrics = {}
        start_time = time.time()
        
        input_path = video.asset.local_path()
        if not os.path.exists(input_path):
            raise ProviderError(f"Source video file not found: {input_path}")

        # 1. Media Information (ffprobe style using ffmpeg -i workaround if ffprobe isn't in imageio_ffmpeg, but it usually is. 
        # Actually imageio-ffmpeg doesn't include ffprobe. We can extract info using ffmpeg -i)
        # However, to be robust we parse ffmpeg -i stderr.
        cmd_info = [self.ffmpeg_exe, "-i", input_path]
        media_info_dict = {"width": 0, "height": 0, "fps": 0, "duration": 0.0, "codec": "", "bitrate": ""}
        try:
            subprocess.run(cmd_info, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        except subprocess.CalledProcessError as e:
            # ffmpeg -i without output always returns exit code 1
            info_output = e.stderr
            
            # Duration: 00:00:19.00, start: 0.000000, bitrate: 264 kb/s
            dur_match = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", info_output)
            if dur_match:
                h, m, s = map(float, dur_match.groups())
                media_info_dict["duration"] = h * 3600 + m * 60 + s
                
            bitrate_match = re.search(r"bitrate: (\d+ kb/s)", info_output)
            if bitrate_match:
                media_info_dict["bitrate"] = bitrate_match.group(1)
                
            # Stream #0:0(und): Video: h264 (Main) (avc1 / 0x31637661), yuv420p(tv, bt709, progressive), 240x240 [SAR 1:1 DAR 1:1], 39 kb/s, 15 fps
            video_stream_match = re.search(r"Stream #\d+:\d+.*?: Video: ([^,]+).*?, (\d+)x(\d+).*?, ([\d\.]+) fps", info_output)
            if video_stream_match:
                media_info_dict["codec"] = video_stream_match.group(1).strip()
                media_info_dict["width"] = int(video_stream_match.group(2))
                media_info_dict["height"] = int(video_stream_match.group(3))
                media_info_dict["fps"] = float(video_stream_match.group(4))
        
        metrics["info_extraction_time"] = time.time() - start_time
        step_start = time.time()

        # 2. Extract Audio (16kHz, Mono, WAV)
        audio_asset = self.asset_manager.create_audio_asset(
            owner_job=job_id,
            owner_step="MEDIA_PROCESSOR",
            creator_provider="FFMPEG",
            extension="wav"
        )
        audio_path = audio_asset.local_path()
        os.makedirs(os.path.dirname(audio_path), exist_ok=True)
        cmd_audio = [self.ffmpeg_exe, "-y", "-i", input_path, "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1", audio_path]
        self._run_command(cmd_audio)
        
        audio = Audio(
            asset=audio_asset,
            duration=Duration(total_ms=int(media_info_dict["duration"] * 1000))
        )
        metrics["audio_extraction_time"] = time.time() - step_start
        step_start = time.time()

        # 3. Silence Detection
        cmd_silence = [self.ffmpeg_exe, "-i", audio_path, "-af", "silencedetect=noise=-30dB:d=0.5", "-f", "null", "-"]
        silence_intervals = []
        try:
            _, stderr = self._run_command(cmd_silence)
            # Parse silence
            starts = re.findall(r"silence_start: ([\d\.]+)", stderr)
            ends = re.findall(r"silence_end: ([\d\.]+)", stderr)
            for s, e in zip(starts, ends):
                silence_intervals.append(SilenceInterval(start=float(s), end=float(e), duration=float(e)-float(s)))
        except ProviderError:
            pass # Ignore silence detection failures
        metrics["silence_detection_time"] = time.time() - step_start
        step_start = time.time()

        # 4. Waveform Generation
        waveform_asset = self.asset_manager.create_image_asset(
            owner_job=job_id,
            owner_step="MEDIA_PROCESSOR",
            creator_provider="FFMPEG",
            extension="png"
        )
        waveform_path = waveform_asset.local_path()
        os.makedirs(os.path.dirname(waveform_path), exist_ok=True)
        cmd_waveform = [self.ffmpeg_exe, "-y", "-i", audio_path, "-filter_complex", "showwavespic=s=640x120", waveform_path]
        self._run_command(cmd_waveform)
        
        # Waveform JSON generation
        import wave
        import struct
        import json
        waveform_data_asset = self.asset_manager.create_data_asset(
            owner_job=job_id,
            owner_step="MEDIA_PROCESSOR",
            creator_provider="FFMPEG",
            extension="json"
        )
        data_path = waveform_data_asset.local_path()
        os.makedirs(os.path.dirname(data_path), exist_ok=True)
        waveform_points = []
        try:
            with wave.open(audio_path, 'rb') as wf:
                n_frames = wf.getnframes()
                # Sample 200 points
                stride = max(1, n_frames // 200)
                raw_data = wf.readframes(n_frames)
                
                # Unpack 16-bit pcm
                fmt = f"<{len(raw_data)//2}h"
                samples = struct.unpack(fmt, raw_data)
                
                for i in range(0, len(samples), stride):
                    chunk = samples[i:i+stride]
                    if chunk:
                        peak = max(abs(min(chunk)), abs(max(chunk)))
                        waveform_points.append(peak / 32768.0)
                        
            with open(data_path, 'w') as f:
                json.dump({"data": waveform_points}, f)
        except Exception as e:
            logger.warning(f"Failed to generate waveform json: {e}")
            with open(data_path, 'w') as f:
                json.dump({"data": []}, f)
                
        metrics["waveform_generation_time"] = time.time() - step_start
    
        step_start = time.time()

        # 5. Thumbnail Generation
        thumbnail_asset = self.asset_manager.create_image_asset(
            owner_job=job_id,
            owner_step="MEDIA_PROCESSOR",
            creator_provider="FFMPEG",
            extension="jpg"
        )
        thumbnail_path = thumbnail_asset.local_path()
        os.makedirs(os.path.dirname(thumbnail_path), exist_ok=True)
        # Take thumbnail at 1 second
        cmd_thumb = [self.ffmpeg_exe, "-y", "-ss", "00:00:01", "-i", input_path, "-vframes", "1", "-q:v", "2", thumbnail_path]
        try:
            self._run_command(cmd_thumb)
        except ProviderError:
            # Fallback to 00:00:00 if video is shorter than 1s
            cmd_thumb_fb = [self.ffmpeg_exe, "-y", "-ss", "00:00:00", "-i", input_path, "-vframes", "1", "-q:v", "2", thumbnail_path]
            self._run_command(cmd_thumb_fb)
            
        metrics["thumbnail_generation_time"] = time.time() - step_start
        step_start = time.time()

        # 6. Keyframes Extraction (1 per 10 seconds)
        import tempfile
        import glob
        keyframes_assets = []
        with tempfile.TemporaryDirectory() as tmpdirname:
            cmd_kf = [self.ffmpeg_exe, "-y", "-i", input_path, "-vf", "fps=1/10", os.path.join(tmpdirname, "kf_%03d.jpg")]
            self._run_command(cmd_kf)
            
            for kf_file in sorted(glob.glob(os.path.join(tmpdirname, "kf_*.jpg"))):
                kf_asset = self.asset_manager.create_image_asset(
                    owner_job=job_id,
                    owner_step="MEDIA_PROCESSOR",
                    creator_provider="FFMPEG",
                    extension="jpg"
                )
                import shutil
                os.makedirs(os.path.dirname(kf_asset.local_path()), exist_ok=True)
                shutil.copy(kf_file, kf_asset.local_path())
                keyframes_assets.append(KeyFrame(timestamp=float(len(keyframes_assets)*10), frame_number=len(keyframes_assets), asset=kf_asset, quality_score=1.0))

        metrics["keyframe_extraction_time"] = time.time() - step_start
        metrics["total_processing_time"] = time.time() - start_time

        
        media_info_model = MediaInfo(
            width=media_info_dict["width"],
            height=media_info_dict["height"],
            fps=media_info_dict["fps"],
            duration=media_info_dict["duration"],
            codec=media_info_dict["codec"],
            bitrate=media_info_dict["bitrate"],
            aspect_ratio=f'{media_info_dict["width"]}:{media_info_dict["height"]}',
            audio_codec="pcm_s16le",
            color_space=None
        )
        
        proc_metrics = ProcessingMetrics(
            info_extraction_time=metrics.get("info_extraction_time", 0.0),
            audio_extraction_time=metrics.get("audio_extraction_time", 0.0),
            silence_detection_time=metrics.get("silence_detection_time", 0.0),
            waveform_generation_time=metrics.get("waveform_generation_time", 0.0),
            thumbnail_generation_time=metrics.get("thumbnail_generation_time", 0.0),
            keyframe_extraction_time=metrics.get("keyframe_extraction_time", 0.0),
            total_processing_time=metrics.get("total_processing_time", 0.0)
        )

        return MediaBundle(
            source_video=video,
            extracted_audio=audio,
            keyframes=keyframes_assets,
            waveform_image=waveform_asset,
            waveform_data=waveform_data_asset,
            thumbnail=thumbnail_asset,
            media_information=media_info_model,
            silence_intervals=silence_intervals,
            processing_metrics=proc_metrics
        )

