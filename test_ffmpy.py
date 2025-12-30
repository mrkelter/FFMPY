"""
Unit tests for ffmpy module
"""
import unittest
from unittest.mock import patch, MagicMock
from ffmpy import FFmpeg, FFprobe, FFmpegError


class TestFFmpeg(unittest.TestCase):
    """Test cases for FFmpeg class."""
    
    def test_init_defaults(self):
        """Test FFmpeg initialization with defaults."""
        ff = FFmpeg()
        self.assertEqual(ff.executable, 'ffmpeg')
        self.assertEqual(ff.inputs, {})
        self.assertEqual(ff.outputs, {})
        self.assertEqual(ff.global_options, [])
    
    def test_init_with_params(self):
        """Test FFmpeg initialization with parameters."""
        ff = FFmpeg(
            executable='custom_ffmpeg',
            inputs={'input.mp4': None},
            outputs={'output.mp4': '-c:v libx264'},
            global_options='-y'
        )
        self.assertEqual(ff.executable, 'custom_ffmpeg')
        self.assertEqual(ff.inputs, {'input.mp4': None})
        self.assertEqual(ff.outputs, {'output.mp4': '-c:v libx264'})
        self.assertEqual(ff.global_options, '-y')
    
    def test_normalize_options_none(self):
        """Test normalizing None options."""
        ff = FFmpeg()
        result = ff._normalize_options(None)
        self.assertEqual(result, [])
    
    def test_normalize_options_string(self):
        """Test normalizing string options."""
        ff = FFmpeg()
        result = ff._normalize_options('-c:v libx264 -crf 23')
        self.assertEqual(result, ['-c:v', 'libx264', '-crf', '23'])
    
    def test_normalize_options_list(self):
        """Test normalizing list options."""
        ff = FFmpeg()
        options = ['-c:v', 'libx264', '-crf', '23']
        result = ff._normalize_options(options)
        self.assertEqual(result, options)
    
    def test_cmd_simple(self):
        """Test simple command generation."""
        ff = FFmpeg(
            inputs={'input.mp4': None},
            outputs={'output.mp4': None}
        )
        cmd = ff.cmd()
        self.assertEqual(cmd, ['ffmpeg', '-i', 'input.mp4', 'output.mp4'])
    
    def test_cmd_with_options(self):
        """Test command generation with options."""
        ff = FFmpeg(
            global_options='-y',
            inputs={'input.mp4': '-ss 10'},
            outputs={'output.mp4': '-c:v libx264'}
        )
        cmd = ff.cmd()
        expected = ['ffmpeg', '-y', '-ss', '10', '-i', 'input.mp4', '-c:v', 'libx264', 'output.mp4']
        self.assertEqual(cmd, expected)
    
    def test_cmd_multiple_inputs_outputs(self):
        """Test command generation with multiple inputs/outputs."""
        ff = FFmpeg(
            inputs={'video.mp4': None, 'audio.mp3': None},
            outputs={'output1.mp4': '-c copy', 'output2.mp4': '-c:v libx264'}
        )
        cmd = ff.cmd()
        self.assertIn('ffmpeg', cmd)
        self.assertIn('-i', cmd)
        self.assertIn('video.mp4', cmd)
        self.assertIn('audio.mp3', cmd)
        self.assertIn('output1.mp4', cmd)
        self.assertIn('output2.mp4', cmd)
    
    @patch('subprocess.run')
    def test_run_success(self, mock_run):
        """Test successful FFmpeg execution."""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout=b'',
            stderr=b''
        )
        
        ff = FFmpeg(
            inputs={'input.mp4': None},
            outputs={'output.mp4': None}
        )
        result = ff.run()
        
        self.assertEqual(result.returncode, 0)
        mock_run.assert_called_once()
    
    @patch('subprocess.run')
    def test_run_failure(self, mock_run):
        """Test failed FFmpeg execution."""
        mock_run.return_value = MagicMock(
            returncode=1,
            stdout=b'',
            stderr=b'Error message'
        )
        
        ff = FFmpeg(
            inputs={'input.mp4': None},
            outputs={'output.mp4': None}
        )
        
        with self.assertRaises(FFmpegError) as context:
            ff.run()
        
        self.assertEqual(context.exception.returncode, 1)
        self.assertIn('failed', str(context.exception))
    
    @patch('subprocess.run')
    def test_run_file_not_found(self, mock_run):
        """Test FFmpeg executable not found."""
        mock_run.side_effect = FileNotFoundError()
        
        ff = FFmpeg(
            inputs={'input.mp4': None},
            outputs={'output.mp4': None}
        )
        
        with self.assertRaises(FFmpegError) as context:
            ff.run()
        
        self.assertIn('not found', str(context.exception))
    
    @patch('subprocess.Popen')
    def test_run_async(self, mock_popen):
        """Test asynchronous FFmpeg execution."""
        mock_process = MagicMock()
        mock_popen.return_value = mock_process
        
        ff = FFmpeg(
            inputs={'input.mp4': None},
            outputs={'output.mp4': None}
        )
        process = ff.run_async()
        
        self.assertEqual(process, mock_process)
        mock_popen.assert_called_once()
    
    def test_repr(self):
        """Test string representation."""
        ff = FFmpeg(
            inputs={'input.mp4': None},
            outputs={'output.mp4': None}
        )
        repr_str = repr(ff)
        self.assertIn('FFmpeg', repr_str)
        self.assertIn('ffmpeg', repr_str)
        self.assertIn('input.mp4', repr_str)


class TestFFprobe(unittest.TestCase):
    """Test cases for FFprobe class."""
    
    def test_init_defaults(self):
        """Test FFprobe initialization with defaults."""
        fp = FFprobe()
        self.assertEqual(fp.executable, 'ffprobe')
        self.assertEqual(fp.inputs, {})
        self.assertEqual(fp.global_options, [])
    
    def test_cmd_simple(self):
        """Test simple FFprobe command generation."""
        fp = FFprobe(
            inputs={'input.mp4': None}
        )
        cmd = fp.cmd()
        self.assertEqual(cmd, ['ffprobe', 'input.mp4'])
    
    def test_cmd_with_options(self):
        """Test FFprobe command with options."""
        fp = FFprobe(
            global_options='-show_format -of json',
            inputs={'input.mp4': None}
        )
        cmd = fp.cmd()
        expected = ['ffprobe', '-show_format', '-of', 'json', 'input.mp4']
        self.assertEqual(cmd, expected)
    
    @patch('subprocess.run')
    def test_run_success(self, mock_run):
        """Test successful FFprobe execution."""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout=b'{"format": {}}',
            stderr=b''
        )
        
        fp = FFprobe(inputs={'input.mp4': None})
        result = fp.run()
        
        self.assertEqual(result.returncode, 0)
        mock_run.assert_called_once()
    
    def test_repr(self):
        """Test FFprobe string representation."""
        fp = FFprobe(inputs={'input.mp4': None})
        repr_str = repr(fp)
        self.assertIn('FFprobe', repr_str)
        self.assertIn('ffprobe', repr_str)


class TestFFmpegError(unittest.TestCase):
    """Test cases for FFmpegError exception."""
    
    def test_error_message(self):
        """Test basic error message."""
        error = FFmpegError('Test error')
        self.assertEqual(str(error), 'Test error')
    
    def test_error_with_cmd(self):
        """Test error with command information."""
        cmd = ['ffmpeg', '-i', 'input.mp4', 'output.mp4']
        error = FFmpegError('Test error', cmd=cmd)
        error_str = str(error)
        self.assertIn('Test error', error_str)
        self.assertIn('Command:', error_str)
        self.assertIn('ffmpeg', error_str)
    
    def test_error_with_stderr(self):
        """Test error with stderr information."""
        stderr = b'FFmpeg error output'
        error = FFmpegError('Test error', stderr=stderr)
        error_str = str(error)
        self.assertIn('Test error', error_str)
        self.assertIn('Stderr:', error_str)
        self.assertIn('FFmpeg error output', error_str)
    
    def test_error_attributes(self):
        """Test error attributes."""
        cmd = ['ffmpeg', '-i', 'input.mp4']
        error = FFmpegError(
            'Test error',
            cmd=cmd,
            returncode=1,
            stdout=b'stdout',
            stderr=b'stderr'
        )
        self.assertEqual(error.cmd, cmd)
        self.assertEqual(error.returncode, 1)
        self.assertEqual(error.stdout, b'stdout')
        self.assertEqual(error.stderr, b'stderr')


if __name__ == '__main__':
    unittest.main()
