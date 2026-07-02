import os
import sys

# Add backend to path so we can import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from app.providers.downloader.youtube.provider import YouTubeProvider
from app.providers.processor.ffmpeg.provider import FFmpegMediaProcessorProvider
from app.pipeline.context import PipelineContext, PipelineJob

def run_smoke_test():
    print("Starting MediaProcessor Smoke Test...")
    
    dl_provider = YouTubeProvider()
    proc_provider = FFmpegMediaProcessorProvider(asset_manager=dl_provider.asset_manager)
    
    # "Me at the zoo"
    test_url = "https://www.youtube.com/watch?v=jNQXAC9IVRw"
    
    try:
        print("1. Ingesting video...")
        video = dl_provider.ingest(test_url)
        
        print("2. Processing media...")
        job = PipelineJob(id="smoke_test_job")
        context = PipelineContext(job=job)
        bundle = proc_provider.process_media(video, context)
        
        print(f"Success! Generated MediaBundle:")
        print(f"Audio Path: {bundle.extracted_audio.asset.local_path()}")
        print(f"Waveform Path: {bundle.waveform.local_path()}")
        print(f"Thumbnail Path: {bundle.thumbnail.local_path()}")
        print(f"Keyframes generated: {len(bundle.keyframes)}")
        print(f"Media Info: {bundle.media_information}")
        print(f"Metrics: {bundle.processing_metrics}")
        print(f"Silence Intervals: {bundle.silence_intervals}")
        
        # Verify files exist
        assert os.path.exists(bundle.extracted_audio.asset.local_path()), "Audio missing"
        assert os.path.exists(bundle.waveform.local_path()), "Waveform missing"
        assert os.path.exists(bundle.thumbnail.local_path()), "Thumbnail missing"
        for kf in bundle.keyframes:
            assert os.path.exists(kf.local_path()), f"Keyframe {kf.local_path()} missing"
            
        print("All assets verified on disk!")
            
    except Exception as e:
        print(f"Smoke test failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_smoke_test()
