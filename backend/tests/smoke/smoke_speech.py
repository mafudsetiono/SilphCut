import os
import sys

# Add backend to path so we can import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from app.providers.downloader.youtube.provider import YouTubeProvider
from app.providers.processor.ffmpeg.provider import FFmpegMediaProcessorProvider
from app.providers.speech.whisper.provider import WhisperSpeechProvider
from app.pipeline.context import PipelineContext, PipelineJob

def run_smoke_test():
    print("Starting SilphCut E2E Smoke Test (Sprint 7)...")
    
    dl_provider = YouTubeProvider()
    proc_provider = FFmpegMediaProcessorProvider(asset_manager=dl_provider.asset_manager)
    speech_provider = WhisperSpeechProvider(asset_manager=dl_provider.asset_manager)
    
    # "Me at the zoo" is very short, good for whisper testing.
    test_url = "https://www.youtube.com/watch?v=jNQXAC9IVRw"
    
    try:
        print("1. Ingesting video...")
        video = dl_provider.ingest(test_url)
        
        print("2. Processing media...")
        job = PipelineJob(id="sprint7_smoke_test")
        context = PipelineContext(job=job)
        media_bundle = proc_provider.process_media(video, context)
        
        print("3. Extracting Speech Intelligence...")
        transcript_bundle = speech_provider.transcribe(media_bundle, context)
        
        print(f"\\nSuccess! Transcript Bundle Generated:")
        print(f"Full Text: {transcript_bundle.full_text[:100]}...")
        print(f"Total Segments: {len(transcript_bundle.segments)}")
        if transcript_bundle.segments:
            print(f"Words in first segment: {len(transcript_bundle.segments[0].words)}")
            print(f"First Word Confidence: {transcript_bundle.segments[0].words[0].confidence}")
        
        print(f"Detected Language: {transcript_bundle.statistics.detected_language}")
        print(f"Transcript Asset Path: {transcript_bundle.asset.local_path()}")
        
        # Verify
        assert os.path.exists(transcript_bundle.asset.local_path()), "Transcript JSON missing"
        assert len(transcript_bundle.segments) > 0, "No segments found"
        assert len(transcript_bundle.segments[0].words) > 0, "No words found"
            
        print("All verifications passed!")
            
    except Exception as e:
        print(f"Smoke test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    run_smoke_test()
