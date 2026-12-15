# Anatomical Terminology handoff

CGI release approved for publication by the instructor. Each site serves the app directory directly on Netlify. Deployment is independent of GitHub pushes.

The local Video folder holds the 1080p H.264 master with audio, selectable captions, chapters and sidecars. The app folder is self-contained with 720p playback and separate WebVTT. Header links target the chapter home and sibling lessons.

ModernGL renders 3D geometry at 24 frames per second on a light background. Sizes, movement, timing, particle density and colors are illustrative. Surface shading and depth effects run on the GPU. The study app includes credits for the adapted anatomical meshes. The laboratory photographs served as visual references and do not appear as side panels. The course outline and PowerPoint remain outside the app.

## Local rebuild

Use Python 3.12 on Windows with Segoe UI and production/requirements.txt. Set KOKORO_DIR to the folder containing kokoro-v1.0.onnx and voices-v1.0.bin. Back up exports before rebuilding.

~~~powershell
python -X utf8 production/voice.py
Set-Location production
npm ci --ignore-scripts
node decode.mjs
python -X utf8 encode.py
~~~

Use Node.js and OpenGL 3.3 or newer. The encoder calls package.py to mux the master and web exports. Edit production/lesson.json for the script and direct.py, other.py, systems.py and terms.py for scene selection. Check the speech segments per scene, timing references in app/study.js, transcripts and chapter home durations after edits.

## Verification

FFmpeg decoded the full audio and video of both exports. Local Chrome passed playback, caption loading, chapter seeks, speed, transcript, still frames, reduced motion and all five study activities. Local Chrome checks covered keyboard access to preferences, reset, persistence, 200% text, extra spacing, high contrast settings and widths from 320 to 1366 pixels. An independent assessment of scientific accuracy, pronunciation, caption timing, screen reader behavior and physical devices remains open.

| File | Bytes | Frames | SHA-256 |
| --- | --- | --- | --- |
| Anatomical Terminology.mp4 | 69194612 | 5666 | 8dbe2ef61fd4d9ffdfec41ec7f507d7f148eabefd6e557276accd5a8a04892cc |
| lesson.mp4 | 23615456 | 5666 | 4f8e55a3affbfcca684c8b016b7d35f9ce6959333f07e1c2e45de74af1e63841 |
