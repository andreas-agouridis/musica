# Musica

Music analysis desktop application that loads audio files and extracts comprehensive musical information including BPM, key signature, spectral features, and more.

Made by Andreas Agouridis

## Features

- **BPM Detection** - Tempo analysis with confidence scoring
- **Key Detection** - Musical key identification using the Krumhansl-Schmuckler algorithm, with mode detection (major/minor), Camelot and Open Key notation
- **Waveform Visualization** - Interactive waveform display with beat markers
- **Spectrogram** - Frequency spectrum visualization over time
- **Spectral Features** - Spectral centroid, bandwidth, rolloff, flatness, zero-crossing rate
- **Chroma Analysis** - Pitch class distribution over time
- **Loudness & Dynamics** - RMS energy, peak amplitude, dynamic range
- **MFCC** - Mel-frequency cepstral coefficients (13 coefficients)
- **Audio Identification** - Optional ACRCloud and Shazam API integration to identify songs and detect samples
- **Multi-format Export** - Export analysis reports as TXT, CSV, or JSON
- **Audio Preview** - Play/pause loaded audio files
- **Dark Theme GUI** - Tabbed interface with 8 analysis panels

## Requirements

- Python 3.8 or higher
- Dependencies listed in `requirements.txt`

## Installation

```bash
pip install -r requirements.txt
```

Or install individually:

```bash
pip install librosa numpy scipy matplotlib Pillow soundfile requests
```

## Usage

```bash
python musica_app.py
```

1. Click "Open Audio File" to load a song (MP3, WAV, FLAC, M4A, OGG, AIFF, and more)
2. Click "Analyze" to run the full analysis
3. Browse through the tabs to view results:
   - Overview - file information and basic stats
   - Tempo & Key - BPM, key, and notation systems
   - Waveform - amplitude waveform
   - Spectrogram - frequency spectrogram
   - Spectral Features - spectral analysis over time
   - Chroma - pitch class distribution
   - Audio ID - ACRCloud/Shazam integration (API keys required)
   - Export - generate and save analysis reports

## Audio Identification

To identify songs and check if they use samples from other tracks:

### ACRCloud
1. Sign up at console.acrcloud.com for free API keys
2. Enter your Host, Access Key, and Access Secret in the Audio ID tab
3. Click "Save Configuration", then "Identify with ACRCloud"

### Shazam
1. Subscribe to the Shazam API on RapidAPI
2. Enter your RapidAPI key in the Audio ID tab
3. Click "Save Configuration", then "Identify with Shazam"

## Audio Preview

Install pygame for audio playback:

```bash
pip install pygame
```

## Project Structure

- `musica_app.py` - Main application (GUI + analysis engine + API clients)
- `requirements.txt` - Python dependencies

## License

MIT License - see LICENSE file for details.
