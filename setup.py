"""Setup configuration for ffmpy package."""
from setuptools import setup
import os


def read_file(filename):
    """Read file contents."""
    here = os.path.abspath(os.path.dirname(__file__))
    with open(os.path.join(here, filename), encoding='utf-8') as f:
        return f.read()


setup(
    name='ffmpy',
    version='0.1.0',
    description='A simple Python wrapper for FFmpeg',
    long_description=read_file('README.md') if os.path.exists('README.md') else '',
    long_description_content_type='text/markdown',
    author='Your Name',
    author_email='your.email@example.com',
    url='https://github.com/yourusername/ffmpy',
    py_modules=['ffmpy'],
    python_requires='>=3.7',
    install_requires=[
        # ImageIO-FFmpeg bundles platform ffmpeg binaries and is used as a fallback
        # If you want the system ffmpeg, install it separately and it will be used.
        'imageio-ffmpeg>=0.4.0'
    ],
    extras_require={
        'dev': ['pytest>=7.0', 'pytest-cov>=4.0'],
    },
    entry_points={
        'console_scripts': [
            'ffmpy=ffmpy:main',
        ],
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Topic :: Multimedia :: Sound/Audio',
        'Topic :: Multimedia :: Video',
        'Topic :: Software Development :: Libraries :: Python Modules',
    ],
    keywords='ffmpeg, ffprobe, video, audio, media, wrapper',
    license='MIT',
    zip_safe=False,
)
