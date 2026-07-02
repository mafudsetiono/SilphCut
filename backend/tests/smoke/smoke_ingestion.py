import os
import sys

# Add backend to path so we can import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from app.providers.downloader.youtube.provider import YouTubeProvider

def run_smoke_test():
    print("Starting YouTubeProvider Smoke Test...")
    provider = YouTubeProvider()
    
    # We use a short, known public video for testing
    # "Me at the zoo" is a classic short video: https://www.youtube.com/watch?v=jNQXAC9IVRw
    test_url = "https://www.youtube.com/watch?v=jNQXAC9IVRw"
    
    try:
        video = provider.ingest(test_url)
        print(f"Success! Extracted Video:")
        print(f"Title: {video.title}")
        print(f"Duration: {video.duration.total_ms} ms")
        print(f"Asset Path: {video.asset.local_path()}")
        print(f"Channel: {video.metadata.get('channel_name')}")
        
        # Verify file exists
        if os.path.exists(video.asset.local_path()):
            print(f"File verified on disk at {video.asset.local_path()}")
            size = os.path.getsize(video.asset.local_path())
            print(f"File size: {size} bytes")
        else:
            print(f"File missing from disk!")
            sys.exit(1)
            
    except Exception as e:
        print(f"Smoke test failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_smoke_test()
