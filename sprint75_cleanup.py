import os
import glob
import shutil
import re

ROOT_DIR = r"d:\SilphCut"
BACKEND_DIR = os.path.join(ROOT_DIR, "backend")

# 1. Remove build scripts
print("Removing build scripts...")
for f in glob.glob(os.path.join(ROOT_DIR, "build_*.py")):
    if os.path.isfile(f):
        os.remove(f)

# 2. Reorganize smoke tests
print("Reorganizing smoke tests...")
smoke_dir = os.path.join(BACKEND_DIR, "tests", "smoke")
os.makedirs(smoke_dir, exist_ok=True)

moves = {
    "smoke_test.py": "smoke_ingestion.py",
    "smoke_test_sprint6.py": "smoke_media.py",
    "smoke_test_sprint7.py": "smoke_speech.py"
}

for src, dst in moves.items():
    src_path = os.path.join(BACKEND_DIR, src)
    dst_path = os.path.join(smoke_dir, dst)
    if os.path.exists(src_path):
        with open(src_path, "r", encoding="utf-8") as file:
            content = file.read()
        
        # Update sys.path.insert
        content = content.replace(
            "sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))",
            "sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))"
        )
        
        with open(dst_path, "w", encoding="utf-8") as file:
            file.write(content)
        
        os.remove(src_path)
        print(f"Moved {src} to {dst_path}")

# 3. Clean runtime storage
print("Cleaning runtime storage...")
storage_dir = os.path.join(BACKEND_DIR, "storage")
if os.path.exists(storage_dir):
    shutil.rmtree(storage_dir)

folders = [
    "audio", "cache", "clips", "data", "downloads",
    "exports", "logs", "subtitles", "thumbnails",
    "transcripts", "waveforms"
]

os.makedirs(storage_dir, exist_ok=True)
for folder in folders:
    f_path = os.path.join(storage_dir, folder)
    os.makedirs(f_path, exist_ok=True)
    with open(os.path.join(f_path, ".gitkeep"), "w", encoding="utf-8") as file:
        file.write("")

# Update .gitignore
gitignore_path = os.path.join(ROOT_DIR, ".gitignore")
gitignore_content = """
# Python
__pycache__/
*.py[cod]
*$py.class
.venv/
env/
venv/
ENV/

# Pytest
.pytest_cache/

# Runtime Storage
backend/storage/*
!backend/storage/**/.gitkeep
backend/storage/.gitkeep

# IDEs
.vscode/
.idea/

# Mac
.DS_Store
"""
with open(gitignore_path, "w", encoding="utf-8") as file:
    file.write(gitignore_content.strip() + "\n")

# 4. Remove __pycache__ and caches
print("Removing __pycache__ and .pytest_cache...")
for root, dirs, files in os.walk(ROOT_DIR, topdown=False):
    for d in dirs:
        if d in ("__pycache__", ".pytest_cache"):
            d_path = os.path.join(root, d)
            try:
                shutil.rmtree(d_path)
            except Exception:
                pass

# 5. README Upgrade
readme_path = os.path.join(ROOT_DIR, "README.md")
readme_content = """
# SilphCut

SilphCut is a modular, local AI Processing Framework for generating and managing short-form video clips using Clean Architecture.

## Features
- AI Pipeline Engine with strict lifecycles.
- Storage Management System.
- YouTube Ingestion (yt-dlp).
- Media Processing (FFmpeg).
- Speech Intelligence Engine (faster-whisper).
- Clean Architecture (Domain, Pipeline, Storage, Providers).

## Architecture Overview
SilphCut heavily utilizes a Domain-Driven Design approach where Core Domain models drive the interfaces. The `PipelineEngine` dynamically loads `PipelineStep`s to fulfill processing, and all storage accesses go strictly through the `AssetManager`.

## Pipeline Diagram
```
Video -> MediaProcessor -> MediaBundle -> SpeechProvider -> TranscriptBundle -> [LLM Analysis] -> [Clip Generator] -> Export
```

## Technology Stack
- **Language**: Python 3.12
- **Web Framework**: FastAPI
- **Processors**: yt-dlp, FFmpeg, faster-whisper (CTranslate2)
- **Dependency Management**: uv

## Quick Start
```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

## Current Sprint Status
- **Sprint 7.5**: Completed - Repository & Project Hygiene Refactoring.
- **Next**: Sprint 8.

## License
MIT License
"""
with open(readme_path, "w", encoding="utf-8") as file:
    file.write(readme_content.strip() + "\n")

# 6. CHANGELOG
changelog_path = os.path.join(ROOT_DIR, "CHANGELOG.md")
changelog_content = """
# Changelog

## v0.2.0 - AI Foundation (Sprints 5-7.5)
- **Sprint 5**: YouTube Ingestion Module (yt-dlp).
- **Sprint 6**: Media Processing Engine (FFmpeg), Audio/Waveform/Thumbnail extraction.
- **Sprint 7**: Speech Intelligence Engine (faster-whisper) with word-level confidence.
- **Sprint 7.5**: Repository Hygiene, Refactoring, and Cleanup.

## v0.1.0 - Foundation (Sprints 1-4)
- **Sprint 1-2**: Foundation, Domain-Driven Models, Contracts.
- **Sprint 3**: Pipeline Engine (Steps, Registry, Context, Job).
- **Sprint 4**: Asset & Storage Engine (AssetManager, Registry, Rollback).
"""
with open(changelog_path, "w", encoding="utf-8") as file:
    file.write(changelog_content.strip() + "\n")

# 7. LICENSE
license_path = os.path.join(ROOT_DIR, "LICENSE")
license_content = """
MIT License

Copyright (c) 2026 SilphCut

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
with open(license_path, "w", encoding="utf-8") as file:
    file.write(license_content.strip() + "\n")

# 8. Engineering Standards
def create_file(name, content):
    with open(os.path.join(ROOT_DIR, name), "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

create_file("CONTRIBUTING.md", "# Contributing\\n\\n1. Fork the repository.\\n2. Create a feature branch.\\n3. Commit your changes.\\n4. Push to the branch.\\n5. Create a new Pull Request.")
create_file("CODE_OF_CONDUCT.md", "# Code of Conduct\\n\\nWe are committed to providing a welcoming and inspiring community for all.")
create_file("SECURITY.md", "# Security Policy\\n\\nIf you discover a security vulnerability within SilphCut, please send an e-mail to the maintainers.")
create_file(".editorconfig", "root = true\\n\\n[*]\\ncharset = utf-8\\nend_of_line = lf\\nindent_size = 4\\nindent_style = space\\ninsert_final_newline = true\\ntrim_trailing_whitespace = true")
create_file(".gitattributes", "* text=auto eol=lf")

print("Cleanup complete.")
