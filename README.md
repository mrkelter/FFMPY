# ffmpy

A simple Python wrapper for FFmpeg and FFprobe, providing a clean and Pythonic interface to work with multimedia files.

## Features

- 🎯 **Simple and intuitive API** - Easy to use wrapper around FFmpeg CLI
- 🔧 **Flexible** - Supports all FFmpeg options and parameters
- 📦 **Lightweight** - No dependencies beyond Python standard library
- ⚡ **Sync and Async** - Run FFmpeg synchronously or asynchronously
- 🛡️ **Error handling** - Proper exception handling with detailed error messages
- 🔍 **FFprobe support** - Analyze media files with FFprobe

## Requirements

- Python 3.7+
- FFmpeg system binary is recommended and will be used when available. If a system ffmpeg is not present, `ffmpy` will attempt to use a bundled ffmpeg binary provided by the `imageio-ffmpeg` dependency (installed automatically).

## Installation

```bash
pip install ffmpy
```

Or install from source:

```bash
git clone https://github.com/yourusername/ffmpy.git
cd ffmpy
pip install -e .
```

## Quick Start

### Basic Video Conversion

```python
from ffmpy import FFmpeg

# Convert a video file
ff = FFmpeg(
    inputs={'input.mp4': None},
    outputs={'output.avi': None}
)
ff.run()
```

### With Options

```python
from ffmpy import FFmpeg

# Convert with specific codec and quality settings
ff = FFmpeg(
    inputs={'input.mp4': None},
    outputs={'output.mp4': '-c:v libx264 -crf 23 -c:a aac -b:a 128k'}
)
ff.run()
```

### Multiple Inputs/Outputs

```python
from ffmpy import FFmpeg

# Merge audio and video
ff = FFmpeg(
    inputs={'video.mp4': None, 'audio.mp3': None},
    outputs={'output.mp4': '-c:v copy -c:a aac'}
)
ff.run()
```

### Global Options

```python
from ffmpy import FFmpeg

# Overwrite output file without asking
ff = FFmpeg(
    global_options='-y',
    inputs={'input.mp4': None},
    outputs={'output.mp4': '-c:v libx264'}
)
ff.run()
```

### Using Lists for Options

```python
from ffmpy import FFmpeg

# Options can be provided as lists for better control
ff = FFmpeg(
    global_options=['-y', '-loglevel', 'error'],
    inputs={'input.mp4': ['-ss', '00:00:10', '-t', '00:00:30']},
    outputs={'output.mp4': ['-c:v', 'libx264', '-crf', '23']}
)
ff.run()
```

### Async Execution

```python
from ffmpy import FFmpeg
import subprocess

# Start FFmpeg process asynchronously
ff = FFmpeg(
    inputs={'input.mp4': None},
    outputs={'output.mp4': '-c:v libx264'}
)

process = ff.run_async(
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE
)

# Do other work...

# Wait for completion
stdout, stderr = process.communicate()
```

### Custom FFmpeg Path

```python
from ffmpy import FFmpeg

# Use FFmpeg from a specific location
ff = FFmpeg(
    executable='C:\\ffmpeg\\bin\\ffmpeg.exe',
    inputs={'input.mp4': None},
    outputs={'output.mp4': None}
)
ff.run()
```

### Get Command Without Running

```python
from ffmpy import FFmpeg

ff = FFmpeg(
    inputs={'input.mp4': None},
    outputs={'output.mp4': '-c:v libx264'}
)

# Get the command as a list
cmd = ff.cmd()
print(' '.join(cmd))
# Output: ffmpeg -i input.mp4 -c:v libx264 output.mp4
```

## FFprobe Usage

Analyze media files using FFprobe:

```python
from ffmpy import FFprobe
import json

# Get media information as JSON
fp = FFprobe(
    inputs={'input.mp4': None},
    global_options='-show_format -show_streams -of json'
)

result = fp.run()
info = json.loads(result.stdout.decode('utf-8'))

print(f"Duration: {info['format']['duration']} seconds")
print(f"Codec: {info['streams'][0]['codec_name']}")
```

## Error Handling

```python
from ffmpy import FFmpeg, FFmpegError

try:
    ff = FFmpeg(
        inputs={'input.mp4': None},
        outputs={'output.mp4': '-c:v libx264'}
    )
    ff.run()
except FFmpegError as e:
    print(f"Error: {e}")
    print(f"Command: {' '.join(e.cmd)}")
    if e.stderr:
        print(f"FFmpeg stderr: {e.stderr.decode('utf-8')}")
```

## Advanced Examples

### Extract Audio from Video

```python
from ffmpy import FFmpeg

ff = FFmpeg(
    inputs={'video.mp4': None},
    outputs={'audio.mp3': '-vn -c:a libmp3lame -q:a 2'}
)
ff.run()
```

### Create Thumbnail

```python
from ffmpy import FFmpeg

ff = FFmpeg(
    inputs={'video.mp4': None},
    outputs={'thumbnail.jpg': '-ss 00:00:05 -vframes 1 -q:v 2'}
)
ff.run()
```

### Resize Video

```python
from ffmpy import FFmpeg

ff = FFmpeg(
    inputs={'input.mp4': None},
    outputs={'output.mp4': '-vf scale=1280:720 -c:a copy'}
)
ff.run()
```

### Stream to RTMP

```python
from ffmpy import FFmpeg

ff = FFmpeg(
    inputs={'input.mp4': ['-re']},
    outputs={'rtmp://server/live/stream': '-c:v libx264 -c:a aac -f flv'}
)
ff.run()
```

## API Reference

### FFmpeg

**`__init__(executable='ffmpeg', inputs=None, outputs=None, global_options=None)`**

- `executable`: Path to ffmpeg binary
- `inputs`: Dict of input files and their options
- `outputs`: Dict of output files and their options
- `global_options`: Global options (before inputs)

**`run(stdout=PIPE, stderr=PIPE, input_data=None, **kwargs)`**

Execute FFmpeg synchronously. Returns `CompletedProcess`.

**`run_async(**kwargs)`**

Execute FFmpeg asynchronously. Returns `Popen` instance.

**`cmd()`**

Get the command as a list of strings.

### FFprobe

**`__init__(executable='ffprobe', inputs=None, global_options=None)`**

Similar to FFmpeg but for FFprobe.

**`run(stdout=PIPE, stderr=PIPE, **kwargs)`**

Execute FFprobe. Returns `CompletedProcess`.

**`cmd()`**

Get the command as a list of strings.

### FFmpegError

Exception raised when FFmpeg/FFprobe execution fails.

**Attributes:**
- `cmd`: Command that was executed
- `returncode`: Process return code
- `stdout`: Process stdout
- `stderr`: Process stderr

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
