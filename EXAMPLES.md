# Examples

This directory contains example scripts demonstrating how to use ffmpy.

## Basic Examples

### simple_conversion.py
Basic video format conversion:

```python
from ffmpy import FFmpeg

# Convert MP4 to AVI
ff = FFmpeg(
    inputs={'input.mp4': None},
    outputs={'output.avi': None}
)
ff.run()
print("Conversion complete!")
```

### with_options.py
Video conversion with encoding options:

```python
from ffmpy import FFmpeg

# Convert with H.264 codec and quality settings
ff = FFmpeg(
    global_options='-y',  # Overwrite output file
    inputs={'input.mp4': None},
    outputs={'output.mp4': '-c:v libx264 -crf 23 -preset medium -c:a aac -b:a 128k'}
)
ff.run()
print("Encoded with H.264!")
```

### extract_audio.py
Extract audio from video:

```python
from ffmpy import FFmpeg

# Extract audio as MP3
ff = FFmpeg(
    inputs={'video.mp4': None},
    outputs={'audio.mp3': '-vn -c:a libmp3lame -q:a 2'}
)
ff.run()
print("Audio extracted!")
```

### create_thumbnail.py
Generate video thumbnail:

```python
from ffmpy import FFmpeg

# Extract frame at 5 seconds as thumbnail
ff = FFmpeg(
    inputs={'video.mp4': None},
    outputs={'thumbnail.jpg': '-ss 00:00:05 -vframes 1 -q:v 2'}
)
ff.run()
print("Thumbnail created!")
```

### probe_info.py
Get media file information with FFprobe:

```python
from ffmpy import FFprobe
import json

# Get media info as JSON
fp = FFprobe(
    global_options='-show_format -show_streams -of json -loglevel error',
    inputs={'input.mp4': None}
)

result = fp.run()
info = json.loads(result.stdout.decode('utf-8'))

# Print duration
duration = float(info['format']['duration'])
print(f"Duration: {duration:.2f} seconds")

# Print video codec
for stream in info['streams']:
    if stream['codec_type'] == 'video':
        print(f"Video codec: {stream['codec_name']}")
        print(f"Resolution: {stream['width']}x{stream['height']}")
```

### async_processing.py
Process video asynchronously:

```python
from ffmpy import FFmpeg
import subprocess

# Start conversion in background
ff = FFmpeg(
    inputs={'input.mp4': None},
    outputs={'output.mp4': '-c:v libx264 -crf 23'}
)

process = ff.run_async(
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE
)

print("Processing in background...")
print(f"Process ID: {process.pid}")

# Do other work here...

# Wait for completion
stdout, stderr = process.communicate()
print("Processing complete!")
```

### error_handling.py
Proper error handling:

```python
from ffmpy import FFmpeg, FFmpegError

try:
    ff = FFmpeg(
        inputs={'input.mp4': None},
        outputs={'output.mp4': '-c:v libx264'}
    )
    ff.run()
    print("Success!")
    
except FFmpegError as e:
    print(f"FFmpeg error: {e}")
    if e.stderr:
        print("Error output:")
        print(e.stderr.decode('utf-8'))
```

## Running the Examples

1. Ensure FFmpeg is installed and in your PATH
2. Have test media files ready (e.g., input.mp4)
3. Run any example:

```bash
python examples/simple_conversion.py
```
