"""
ffmpy - A simple Python wrapper for FFmpeg
"""
import subprocess
import shlex
import argparse
import sys
import shutil
from typing import Dict, List, Optional, Union


class FFmpeg:
    """
    FFmpeg wrapper class that provides a Pythonic interface to FFmpeg CLI.
    
    Example:
        >>> ff = FFmpeg(
        ...     inputs={'input.mp4': None},
        ...     outputs={'output.mp4': '-c:v libx264 -crf 23'}
        ... )
        >>> ff.run()
    """
    
    def __init__(
        self,
        executable: str = 'ffmpeg',
        inputs: Optional[Dict[str, Optional[Union[str, List[str]]]]] = None,
        outputs: Optional[Dict[str, Optional[Union[str, List[str]]]]] = None,
        global_options: Optional[Union[str, List[str]]] = None
    ):
        """
        Initialize FFmpeg wrapper.
        
        Args:
            executable: Path to ffmpeg executable (default: 'ffmpeg')
            inputs: Dictionary mapping input files to their options
                   e.g., {'input.mp4': None} or {'input.mp4': '-re'}
            outputs: Dictionary mapping output files to their options
                    e.g., {'output.mp4': '-c:v libx264 -crf 23'}
            global_options: Global options applied before inputs
                          e.g., '-y' for overwrite or ['-loglevel', 'error']
        """
        # Resolve executable: prefer provided path, then system ffmpeg, then bundled imageio-ffmpeg
        self.inputs = inputs or {}
        self.outputs = outputs or {}
        self.global_options = global_options or []

        resolved_executable = executable

        # If user requested default 'ffmpeg', check system PATH first
        if executable == 'ffmpeg':
            if shutil.which('ffmpeg'):
                resolved_executable = 'ffmpeg'
            else:
                # Try to use imageio-ffmpeg bundled binary if available
                try:
                    import imageio_ffmpeg as _imageio_ffmpeg
                    get_exe = getattr(_imageio_ffmpeg, 'get_ffmpeg_exe', None)
                    if get_exe is None:
                        get_exe = getattr(_imageio_ffmpeg, 'get_exe', None)
                    if callable(get_exe):
                        resolved_executable = get_exe()
                except Exception:
                    # keep unresolved executable; subprocess will raise FileNotFoundError later
                    resolved_executable = executable

        self.executable = resolved_executable
        
    def _normalize_options(self, options: Optional[Union[str, List[str]]]) -> List[str]:
        """
        Normalize options to a list of strings.
        
        Args:
            options: String of options or list of option strings
            
        Returns:
            List of option strings
        """
        if options is None:
            return []
        if isinstance(options, str):
            return shlex.split(options)
        return options
    
    def cmd(self) -> List[str]:
        """
        Build the complete FFmpeg command as a list.
        
        Returns:
            List of command components
        """
        cmd = [self.executable]
        
        # Add global options
        cmd.extend(self._normalize_options(self.global_options))
        
        # Add inputs
        for input_file, options in self.inputs.items():
            cmd.extend(self._normalize_options(options))
            cmd.extend(['-i', input_file])
        
        # Add outputs
        for output_file, options in self.outputs.items():
            cmd.extend(self._normalize_options(options))
            cmd.append(output_file)
        
        return cmd
    
    def run(
        self,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        input_data: Optional[bytes] = None,
        **kwargs
    ) -> subprocess.CompletedProcess:
        """
        Execute the FFmpeg command.
        
        Args:
            stdout: How to handle stdout (default: PIPE)
            stderr: How to handle stderr (default: PIPE)
            input_data: Data to send to stdin
            **kwargs: Additional arguments passed to subprocess.run()
            
        Returns:
            CompletedProcess instance
            
        Raises:
            FFmpegError: If FFmpeg execution fails
        """
        cmd = self.cmd()
        
        try:
            result = subprocess.run(
                cmd,
                stdout=stdout,
                stderr=stderr,
                input=input_data,
                **kwargs
            )
            
            if result.returncode != 0:
                # Try several ways to coerce the returncode into an int
                rc = getattr(result, 'returncode', None)
                try:
                    rc = int(rc)
                except Exception:
                    # Fallback: check __dict__ for mocked attributes
                    if hasattr(result, '__dict__'):
                        rc = result.__dict__.get('returncode', rc)
                    try:
                        rc = int(rc) if rc is not None else None
                    except Exception:
                        rc = None

                # Debug prints removed
                raise FFmpegError(
                    f'FFmpeg command failed with return code {rc}',
                    cmd=cmd,
                    returncode=rc,
                    stdout=getattr(result, 'stdout', None),
                    stderr=getattr(result, 'stderr', None)
                )
            
            return result
            
        except FileNotFoundError:
            raise FFmpegError(
                f'FFmpeg executable not found: {self.executable}',
                cmd=cmd
            )
        except Exception as e:
            # Preserve existing FFmpegError raised above
            if isinstance(e, FFmpegError):
                raise
            raise FFmpegError(
                f'Error running FFmpeg: {str(e)}',
                cmd=cmd
            ) from e
    
    def run_async(self, **kwargs) -> subprocess.Popen:
        """
        Execute FFmpeg command asynchronously.
        
        Args:
            **kwargs: Arguments passed to subprocess.Popen()
            
        Returns:
            Popen instance for the running process
        """
        cmd = self.cmd()
        
        try:
            return subprocess.Popen(cmd, **kwargs)
        except FileNotFoundError:
            raise FFmpegError(
                f'FFmpeg executable not found: {self.executable}',
                cmd=cmd
            )
        except Exception as e:
            raise FFmpegError(
                f'Error starting FFmpeg: {str(e)}',
                cmd=cmd
            ) from e
    
    def __repr__(self) -> str:
        """String representation of the FFmpeg instance."""
        return f"FFmpeg(cmd={' '.join(self.cmd())})"


class FFprobe:
    """
    FFprobe wrapper class for analyzing media files.
    
    Example:
        >>> fp = FFprobe(
        ...     inputs={'input.mp4': None},
        ...     global_options='-show_format -show_streams -of json'
        ... )
        >>> result = fp.run()
    """
    
    def __init__(
        self,
        executable: str = 'ffprobe',
        inputs: Optional[Dict[str, Optional[Union[str, List[str]]]]] = None,
        global_options: Optional[Union[str, List[str]]] = None
    ):
        """
        Initialize FFprobe wrapper.
        
        Args:
            executable: Path to ffprobe executable (default: 'ffprobe')
            inputs: Dictionary mapping input files to their options
            global_options: Global options for ffprobe
        """
        self.executable = executable
        self.inputs = inputs or {}
        self.global_options = global_options or []
    
    def _normalize_options(self, options: Optional[Union[str, List[str]]]) -> List[str]:
        """Normalize options to a list of strings."""
        if options is None:
            return []
        if isinstance(options, str):
            return shlex.split(options)
        return options
    
    def cmd(self) -> List[str]:
        """Build the complete FFprobe command."""
        cmd = [self.executable]
        
        # Add global options
        cmd.extend(self._normalize_options(self.global_options))
        
        # Add inputs
        for input_file, options in self.inputs.items():
            cmd.extend(self._normalize_options(options))
            cmd.append(input_file)
        
        return cmd
    
    def run(
        self,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        **kwargs
    ) -> subprocess.CompletedProcess:
        """
        Execute the FFprobe command.
        
        Args:
            stdout: How to handle stdout (default: PIPE)
            stderr: How to handle stderr (default: PIPE)
            **kwargs: Additional arguments passed to subprocess.run()
            
        Returns:
            CompletedProcess instance
            
        Raises:
            FFmpegError: If FFprobe execution fails
        """
        cmd = self.cmd()
        
        try:
            result = subprocess.run(
                cmd,
                stdout=stdout,
                stderr=stderr,
                **kwargs
            )
            
            if result.returncode != 0:
                # Try several ways to coerce the returncode into an int
                rc = getattr(result, 'returncode', None)
                try:
                    rc = int(rc)
                except Exception:
                    # Fallback: check __dict__ for mocked attributes
                    if hasattr(result, '__dict__'):
                        rc = result.__dict__.get('returncode', rc)
                    try:
                        rc = int(rc) if rc is not None else None
                    except Exception:
                        rc = None
                raise FFmpegError(
                    f'FFprobe command failed with return code {rc}',
                    cmd=cmd,
                    returncode=rc,
                    stdout=getattr(result, 'stdout', None),
                    stderr=getattr(result, 'stderr', None)
                )
            
            return result
            
        except FileNotFoundError:
            raise FFmpegError(
                f'FFprobe executable not found: {self.executable}',
                cmd=cmd
            )
        except Exception as e:
            # Preserve existing FFmpegError raised above
            if isinstance(e, FFmpegError):
                raise
            raise FFmpegError(
                f'Error running FFprobe: {str(e)}',
                cmd=cmd
            ) from e
    
    def __repr__(self) -> str:
        """String representation of the FFprobe instance."""
        return f"FFprobe(cmd={' '.join(self.cmd())})"


class FFmpegError(Exception):
    """Exception raised when FFmpeg/FFprobe execution fails."""
    
    def __init__(
        self,
        message: str,
        cmd: Optional[List[str]] = None,
        returncode: Optional[int] = None,
        stdout: Optional[bytes] = None,
        stderr: Optional[bytes] = None
    ):
        """
        Initialize FFmpegError.
        
        Args:
            message: Error message
            cmd: Command that was executed
            returncode: Return code from the process
            stdout: Stdout from the process
            stderr: Stderr from the process
        """
        super().__init__(message)
        self.cmd = cmd
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr
    
    def __str__(self) -> str:
        """String representation of the error."""
        msg = super().__str__()
        if self.cmd:
            msg += f'\nCommand: {" ".join(self.cmd)}'
        if self.stderr:
            try:
                stderr_str = self.stderr.decode('utf-8', errors='replace')
                msg += f'\nStderr: {stderr_str}'
            except:
                pass
        return msg


__version__ = '0.1.0'
__all__ = ['FFmpeg', 'FFprobe', 'FFmpegError']


def main():
    """Command-line interface for ffmpy."""
    parser = argparse.ArgumentParser(
        prog='ffmpy',
        description='Python wrapper for FFmpeg - convert and process media files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Simple conversion
  ffmpy -i input.mp4 -o output.avi
  
  # With encoding options
  ffmpy -i input.mp4 -o output.mp4 --output-options "-c:v libx264 -crf 23"
  
  # Multiple inputs
  ffmpy -i video.mp4 -i audio.mp3 -o output.mp4 --output-options "-c:v copy -c:a aac"
  
  # Extract audio
  ffmpy -i video.mp4 -o audio.mp3 --output-options "-vn -q:a 2"
  
  # Probe media info
  ffmpy --probe input.mp4
  
  # Show command without running
  ffmpy -i input.mp4 -o output.mp4 --dry-run
"""
    )
    
    # Mode selection
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        '--probe',
        metavar='FILE',
        help='Probe media file with FFprobe (returns JSON format)'
    )
    
    # Input/Output files
    parser.add_argument(
        '-i', '--input',
        action='append',
        dest='inputs',
        metavar='FILE',
        help='Input file (can be specified multiple times)'
    )
    
    parser.add_argument(
        '-o', '--output',
        action='append',
        dest='outputs',
        metavar='FILE',
        help='Output file (can be specified multiple times)'
    )
    
    # Options
    parser.add_argument(
        '-g', '--global-options',
        metavar='OPTIONS',
        help='Global FFmpeg options (e.g., "-y -loglevel error")'
    )
    
    parser.add_argument(
        '--input-options',
        action='append',
        dest='input_options',
        metavar='OPTIONS',
        help='Options for corresponding input file (order matters)'
    )
    
    parser.add_argument(
        '--output-options',
        action='append',
        dest='output_options',
        metavar='OPTIONS',
        help='Options for corresponding output file (order matters)'
    )
    
    # Executables
    parser.add_argument(
        '--ffmpeg',
        default='ffmpeg',
        metavar='PATH',
        help='Path to ffmpeg executable (default: ffmpeg)'
    )
    
    parser.add_argument(
        '--ffprobe',
        default='ffprobe',
        metavar='PATH',
        help='Path to ffprobe executable (default: ffprobe)'
    )
    
    # Behavior
    parser.add_argument(
        '-y', '--overwrite',
        action='store_true',
        help='Overwrite output files without asking'
    )
    
    parser.add_argument(
        '-n', '--no-overwrite',
        action='store_true',
        help='Do not overwrite output files'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Show FFmpeg output'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Print command without executing'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version=f'%(prog)s {__version__}'
    )
    
    args = parser.parse_args()
    
    # Handle probe mode
    if args.probe:
        return _run_probe(args)
    
    # Validate inputs and outputs
    if not args.inputs:
        parser.error('At least one input file (-i) is required')
    
    if not args.outputs:
        parser.error('At least one output file (-o) is required')
    
    # Build global options
    global_opts = []
    if args.global_options:
        global_opts = args.global_options
    elif args.overwrite:
        global_opts = '-y'
    elif args.no_overwrite:
        global_opts = '-n'
    
    # Build inputs dictionary
    inputs = {}
    input_opts_list = args.input_options or []
    for idx, input_file in enumerate(args.inputs):
        opts = input_opts_list[idx] if idx < len(input_opts_list) else None
        inputs[input_file] = opts
    
    # Build outputs dictionary
    outputs = {}
    output_opts_list = args.output_options or []
    for idx, output_file in enumerate(args.outputs):
        opts = output_opts_list[idx] if idx < len(output_opts_list) else None
        outputs[output_file] = opts
    
    # Create FFmpeg instance
    ff = FFmpeg(
        executable=args.ffmpeg,
        global_options=global_opts,
        inputs=inputs,
        outputs=outputs
    )
    
    # Show command
    cmd = ff.cmd()
    if args.dry_run or args.verbose:
        print('Command:', ' '.join(cmd))
    
    if args.dry_run:
        return 0
    
    # Run FFmpeg
    try:
        if args.verbose:
            ff.run(stdout=None, stderr=None)
        else:
            result = ff.run()
            if result.stderr:
                # Show errors even in non-verbose mode
                stderr_text = result.stderr.decode('utf-8', errors='replace')
                if stderr_text.strip():
                    print(stderr_text, file=sys.stderr)
        
        print('✓ Complete')
        return 0
        
    except FFmpegError as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print('\n✗ Interrupted', file=sys.stderr)
        return 130


def _run_probe(args):
    """Run FFprobe on a media file."""
    fp = FFprobe(
        executable=args.ffprobe,
        global_options='-show_format -show_streams -of json -loglevel error',
        inputs={args.probe: None}
    )
    
    cmd = fp.cmd()
    if args.dry_run or args.verbose:
        print('Command:', ' '.join(cmd))
    
    if args.dry_run:
        return 0
    
    try:
        result = fp.run()
        # Print JSON output
        print(result.stdout.decode('utf-8'))
        return 0
        
    except FFmpegError as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
