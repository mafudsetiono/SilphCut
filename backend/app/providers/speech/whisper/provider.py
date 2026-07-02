import os
import json
import uuid
import time
import logging
from typing import Optional, Any, Dict, List
from faster_whisper import WhisperModel

from ....contracts.providers import SpeechProviderContract
from ....core.exceptions import ProviderError
from ....domain.models import MediaBundle, TranscriptBundle, TranscriptSegment, Word, SpeechStatistics, SpeechProcessingMetrics
from ....pipeline.context import PipelineContext
from ....storage.manager import AssetManager
from ....storage.providers import LocalStorageProvider
from ....storage.registry import InMemoryAssetRegistry

logger = logging.getLogger(__name__)

class WhisperSpeechProvider(SpeechProviderContract):
    def __init__(self, asset_manager: Optional[AssetManager] = None):
        self.asset_manager = asset_manager or AssetManager(LocalStorageProvider("storage"), InMemoryAssetRegistry())
        self.model_size = "tiny"
        self.compute_type = "int8"
        self.device = "cpu"
        self.model = None

    def initialize(self) -> None:
        if self.model is None:
            self.model = WhisperModel(self.model_size, device=self.device, compute_type=self.compute_type)

    def validate(self) -> bool:
        return True

    def health_check(self) -> bool:
        return True

    def shutdown(self) -> None:
        pass

    def transcribe(self, media: MediaBundle, context: PipelineContext) -> TranscriptBundle:
        job_id = context.job.id if context and context.job else str(uuid.uuid4())
        
        self.initialize()
        
        audio_path = media.extracted_audio.asset.local_path()
        if not os.path.exists(audio_path):
            raise ProviderError(f"Audio file not found: {audio_path}")

        start_time = time.time()
        
        # Run Whisper
        segments_gen, info = self.model.transcribe(audio_path, word_timestamps=True)
        
        segments = []
        full_text = []
        total_words = 0
        speaking_duration = 0.0
        
        for idx, seg in enumerate(segments_gen):
            words = []
            seg_conf_sum = 0.0
            
            for w in seg.words:
                words.append(Word(
                    text=w.word.strip(),
                    start=w.start,
                    end=w.end,
                    confidence=w.probability
                ))
                seg_conf_sum += w.probability
                total_words += 1
                speaking_duration += (w.end - w.start)
            
            avg_conf = seg_conf_sum / len(seg.words) if seg.words else 0.0
            
            ts = TranscriptSegment(
                id=f"seg_{idx}",
                text=seg.text.strip(),
                start=seg.start,
                end=seg.end,
                duration=seg.end - seg.start,
                average_confidence=avg_conf,
                words=words,
                speaker=None
            )
            segments.append(ts)
            full_text.append(seg.text.strip())
            
        execution_time = time.time() - start_time
        
        # Calculate stats
        total_audio_dur = media.media_information.duration
        silence_dur = total_audio_dur - speaking_duration
        speech_rate = total_words / (speaking_duration / 60.0) if speaking_duration > 0 else 0
        
        stats = SpeechStatistics(
            total_words=total_words,
            total_segments=len(segments),
            speaking_duration=speaking_duration,
            silence_duration=silence_dur,
            speech_rate=speech_rate,
            detected_language=info.language
        )
        
        metrics = SpeechProcessingMetrics(
            transcription_time=execution_time,
            model_name="faster-whisper",
            model_version=self.model_size,
            device=self.device,
            memory_usage=0.0,
            execution_time=execution_time
        )
        
        # Save transcript as JSON asset
        transcript_asset = self.asset_manager.create_transcript_asset(
            owner_job=job_id,
            owner_step="SPEECH_INTELLIGENCE",
            creator_provider="WHISPER",
            extension="json"
        )
        asset_path = transcript_asset.local_path()
        os.makedirs(os.path.dirname(asset_path), exist_ok=True)
        
        bundle = TranscriptBundle(
            asset=transcript_asset,
            full_text=" ".join(full_text),
            segments=segments,
            statistics=stats,
            metrics=metrics
        )
        
        with open(asset_path, "w", encoding="utf-8") as f:
            f.write(bundle.model_dump_json(indent=2))
            
        return bundle
