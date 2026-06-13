"""
  Musica - Music Analysis Application
  Made by Andreas Agouridis
  Version 1.0.1
"""

import os
import io
import csv
import json
import time
import base64
import hashlib
import threading
import warnings
import traceback
from datetime import timedelta
from pathlib import Path
from collections import Counter

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import numpy as np

warnings.filterwarnings("ignore")

HAS_LIBROSA = False
HAS_MATPLOTLIB = False
HAS_SOUNDFILE = False
HAS_REQUESTS = False
HAS_PIL = False

try:
    import librosa
    import librosa.display
    HAS_LIBROSA = True
except ImportError:
    pass

try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    pass

try:
    import soundfile as sf
    HAS_SOUNDFILE = True
except ImportError:
    pass

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    pass

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except ImportError:
    pass


APP_NAME = "Musica"
AUTHOR = "Andreas Agouridis"
VERSION = "1.0.1"
BG_COLOR = "#1a1a2e"
FG_COLOR = "#e0e0e0"
ACCENT_COLOR = "#e94560"
SECONDARY_COLOR = "#0f3460"
TERTIARY_COLOR = "#16213e"
SUCCESS_COLOR = "#4ecca3"
WARNING_COLOR = "#ffc107"

MAJOR_PROFILES = {
    "C":  [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88],
    "C#": [2.88, 6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29],
    "D":  [2.29, 2.88, 6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66],
    "D#": [3.66, 2.29, 2.88, 6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39],
    "E":  [2.39, 3.66, 2.29, 2.88, 6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19],
    "F":  [5.19, 2.39, 3.66, 2.29, 2.88, 6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52],
    "F#": [2.52, 5.19, 2.39, 3.66, 2.29, 2.88, 6.35, 2.23, 3.48, 2.33, 4.38, 4.09],
    "G":  [4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88, 6.35, 2.23, 3.48, 2.33, 4.38],
    "G#": [4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88, 6.35, 2.23, 3.48, 2.33],
    "A":  [2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88, 6.35, 2.23, 3.48],
    "A#": [3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88, 6.35, 2.23],
    "B":  [2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88, 6.35],
}

MINOR_PROFILES = {
    "C":  [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17],
    "C#": [3.17, 6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34],
    "D":  [3.34, 3.17, 6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69],
    "D#": [2.69, 3.34, 3.17, 6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98],
    "E":  [3.98, 2.69, 3.34, 3.17, 6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75],
    "F":  [4.75, 3.98, 2.69, 3.34, 3.17, 6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54],
    "F#": [2.54, 4.75, 3.98, 2.69, 3.34, 3.17, 6.33, 2.68, 3.52, 5.38, 2.60, 3.53],
    "G":  [3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17, 6.33, 2.68, 3.52, 5.38, 2.60],
    "G#": [2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17, 6.33, 2.68, 3.52, 5.38],
    "A":  [5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17, 6.33, 2.68, 3.52],
    "A#": [3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17, 6.33, 2.68],
    "B":  [2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17, 6.33],
}

NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

CAMELOT_KEYS = {
    "C": "8B", "C#": "8B", "D": "10B", "D#": "10B", "E": "12B", "F": "1B",
    "F#": "1B", "G": "3B", "G#": "3B", "A": "5B", "A#": "5B", "B": "7B",
    "Cm": "5A", "C#m": "5A", "Dm": "7A", "D#m": "7A", "Em": "9A", "Fm": "11A",
    "F#m": "11A", "Gm": "1A", "G#m": "1A", "Am": "3A", "A#m": "3A", "Bm": "5A",
}

OPEN_KEY = {
    "C": "1B", "C#": "1B", "D": "3B", "D#": "3B", "E": "5B", "F": "6B",
    "F#": "6B", "G": "8B", "G#": "8B", "A": "10B", "A#": "10B", "B": "12B",
    "Cm": "1A", "C#m": "1A", "Dm": "3A", "D#m": "3A", "Em": "5A", "Fm": "6A",
    "F#m": "6A", "Gm": "8A", "G#m": "8A", "Am": "10A", "A#m": "10A", "Bm": "12A",
}


class AudioAnalyzer:
    def __init__(self):
        self.file_path = None
        self.file_name = ""
        self.file_size = 0
        self.file_format = ""
        self.y = None
        self.sr = None
        self.duration = 0.0
        self.channels = 0
        self.sample_rate = 0
        self.bit_depth = 16
        self.analyzed = False

        self.bpm = 0.0
        self.bpm_confidence = 0.0
        self.key = ""
        self.key_confidence = 0.0
        self.key_mode = ""
        self.camelot_key = ""
        self.open_key = ""

        self.rms_energy = 0.0
        self.peak_amplitude = 0.0
        self.zero_crossing_rate = 0.0
        self.spectral_centroid = 0.0
        self.spectral_bandwidth = 0.0
        self.spectral_rolloff = 0.0
        self.spectral_flatness = 0.0
        self.mfcc_mean = np.array([])
        self.chroma_features = None
        self.beat_frames = None
        self.segments = []

    def load(self, file_path):
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        if not HAS_LIBROSA:
            raise RuntimeError("librosa is required. Install with: pip install librosa")
        self.file_path = file_path
        self.file_name = os.path.basename(file_path)
        self.file_size = os.path.getsize(file_path)
        ext = os.path.splitext(file_path)[1].lower()
        self.file_format = ext[1:] if ext else "unknown"
        self.y, self.sr = librosa.load(file_path, sr=None, mono=True)
        self.duration = librosa.get_duration(y=self.y, sr=self.sr)
        self.sample_rate = self.sr
        try:
            with sf.SoundFile(file_path) as f:
                self.channels = f.channels
                bd = f.subtype_info.split("_")[-1] if "_" in f.subtype_info else "16"
                self.bit_depth = int(bd) if bd.isdigit() else 16
        except Exception:
            self.channels = 1
            self.bit_depth = 16
        self.analyzed = False
        return True

    def analyze_all(self, progress_callback=None):
        if self.y is None or self.sr is None:
            raise RuntimeError("No audio loaded")
        self.analyzed = False

        def progress(step, total, msg):
            if progress_callback:
                progress_callback(int(step / total * 100), msg)

        steps = [
            (1, "Analyzing tempo...", self._analyze_tempo),
            (2, "Detecting musical key...", self._analyze_key),
            (3, "Extracting spectral features...", self._analyze_spectral),
            (4, "Computing chromagram...", self._compute_chroma),
            (5, "Detecting beats...", self._detect_beats),
            (6, "Computing MFCC...", self._compute_mfcc),
            (7, "Analyzing loudness...", self._analyze_loudness),
            (8, "Finalizing...", None),
        ]
        total = len(steps)
        for step, msg, func in steps:
            progress(step, total, msg)
            if func is not None:
                try:
                    func()
                except Exception:
                    pass

        self.analyzed = True
        return True

    def _analyze_tempo(self):
        tempo_arr = librosa.beat.beat_track(y=self.y, sr=self.sr)
        if isinstance(tempo_arr, (tuple, list)):
            tempo = float(np.asarray(tempo_arr[0]).item())
            beats = tempo_arr[1]
        else:
            tempo = float(np.asarray(tempo_arr).item())
            beats = np.array([])
        self.bpm = tempo
        self.bpm_confidence = 0.0
        hop_length = 512
        onset_env = librosa.onset.onset_strength(y=self.y, sr=self.sr, hop_length=hop_length)
        if len(onset_env) > 0:
            ac = np.correlate(onset_env, onset_env, mode="same")
            mid = len(ac) // 2
            if mid > 0:
                self.bpm_confidence = min(float(ac[mid] / (ac[0] + 1e-10)), 1.0)

    def _analyze_key(self):
        chroma = librosa.feature.chroma_cqt(y=self.y, sr=self.sr)
        chroma_mean = np.mean(chroma, axis=1)
        cmax = np.max(chroma_mean)
        if cmax > 0:
            chroma_mean = chroma_mean / cmax

        best_key = "C"
        best_mode = "major"
        best_score = -1e10
        for key_name in NOTES:
            profile = np.array(MAJOR_PROFILES[key_name]) / np.max(MAJOR_PROFILES[key_name])
            score = float(np.dot(chroma_mean, profile))
            if score > best_score:
                best_score = score
                best_key = key_name
                best_mode = "major"

            profile_min = np.array(MINOR_PROFILES[key_name]) / np.max(MINOR_PROFILES[key_name])
            score_min = float(np.dot(chroma_mean, profile_min))
            if score_min > best_score:
                best_score = score_min
                best_key = key_name
                best_mode = "minor"

        self.key = best_key
        self.key_mode = best_mode
        major_p = np.array(MAJOR_PROFILES.get(best_key, MAJOR_PROFILES["C"])) / np.max(MAJOR_PROFILES["C"])
        minor_p = np.array(MINOR_PROFILES.get(best_key, MINOR_PROFILES["C"])) / np.max(MINOR_PROFILES["C"])
        corr_major = float(np.dot(chroma_mean, major_p))
        corr_minor = float(np.dot(chroma_mean, minor_p))
        max_possible = float(np.dot(np.ones(12), major_p))
        self.key_confidence = min(max(corr_major, corr_minor) / (max_possible + 1e-10), 1.0)

        key_display = f"{best_key}{'' if best_mode == 'major' else 'm'}"
        self.camelot_key = CAMELOT_KEYS.get(key_display, "N/A")
        self.open_key = OPEN_KEY.get(key_display, "N/A")

    def _analyze_spectral(self):
        self.spectral_centroid = float(np.mean(librosa.feature.spectral_centroid(y=self.y, sr=self.sr)))
        self.spectral_bandwidth = float(np.mean(librosa.feature.spectral_bandwidth(y=self.y, sr=self.sr)))
        self.spectral_rolloff = float(np.mean(librosa.feature.spectral_rolloff(y=self.y, sr=self.sr)))
        self.spectral_flatness = float(np.mean(librosa.feature.spectral_flatness(y=self.y, sr=self.sr)))
        self.zero_crossing_rate = float(np.mean(librosa.feature.zero_crossing_rate(y=self.y)))

    def _compute_chroma(self):
        try:
            self.chroma_features = librosa.feature.chroma_cqt(y=self.y, sr=self.sr)
        except Exception:
            try:
                self.chroma_features = librosa.feature.chroma_stft(y=self.y, sr=self.sr)
            except Exception:
                pass

    def _detect_beats(self):
        result = librosa.beat.beat_track(y=self.y, sr=self.sr)
        if isinstance(result, (tuple, list)) and len(result) > 1:
            self.beat_frames = np.atleast_1d(np.asarray(result[1]))
        else:
            self.beat_frames = np.array([])

    def _compute_mfcc(self):
        mfcc = librosa.feature.mfcc(y=self.y, sr=self.sr, n_mfcc=13)
        self.mfcc_mean = np.mean(mfcc, axis=1)

    def _analyze_loudness(self):
        self.rms_energy = float(np.sqrt(np.mean(self.y ** 2)))
        self.peak_amplitude = float(np.max(np.abs(self.y)))

    def get_file_info(self):
        return {
            "File Name": self.file_name,
            "File Size": self._format_size(self.file_size),
            "Format": self.file_format.upper(),
            "Duration": self._format_time(self.duration),
            "Sample Rate": f"{self.sample_rate} Hz",
            "Channels": str(self.channels),
            "Bit Depth": str(self.bit_depth),
        }

    def get_key_display(self):
        if not self.key:
            return "N/A"
        return f"{self.key}{'' if self.key_mode == 'major' else 'm'}"

    def get_bpm_display(self):
        return f"{self.bpm:.1f} BPM" if self.bpm else "N/A"

    def get_summary(self):
        return {
            "BPM": self.get_bpm_display(),
            "Key": self.get_key_display(),
            "Key Confidence": f"{self.key_confidence * 100:.1f}%",
            "Camelot Key": self.camelot_key,
            "Open Key": self.open_key,
            "Duration": self._format_time(self.duration),
            "Spectral Centroid": f"{self.spectral_centroid:.1f} Hz",
            "Spectral Bandwidth": f"{self.spectral_bandwidth:.1f} Hz",
            "Spectral Rolloff": f"{self.spectral_rolloff:.1f} Hz",
            "Spectral Flatness": f"{self.spectral_flatness:.4f}",
            "Zero Crossing Rate": f"{self.zero_crossing_rate:.4f}",
            "RMS Energy": f"{self.rms_energy:.4f}",
            "Peak Amplitude": f"{self.peak_amplitude:.4f}",
            "BPM Confidence": f"{self.bpm_confidence * 100:.1f}%",
        }

    @staticmethod
    def _format_size(size_bytes):
        for unit in ["B", "KB", "MB", "GB"]:
            if size_bytes < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} TB"

    @staticmethod
    def _format_time(seconds):
        return str(timedelta(seconds=int(seconds)))


class ACRCloudClient:
    def __init__(self):
        self.host = ""
        self.access_key = ""
        self.access_secret = ""
        self.last_result = None

    def configure(self, host, access_key, access_secret):
        self.host = host
        self.access_key = access_key
        self.access_secret = access_secret

    def is_configured(self):
        return bool(self.host and self.access_key and self.access_secret)

    def recognize(self, file_path):
        if not self.is_configured():
            return {"error": "ACRCloud not configured"}
        if not HAS_REQUESTS:
            return {"error": "requests library is required"}
        try:
            hmac = __import__("hmac")
            timestamp = str(int(time.time()))
            http_method = "POST"
            http_uri = "/v1/identify"
            data_type = "audio"
            sig_version = "1"
            sample_bytes = 8192
            with open(file_path, "rb") as f:
                sample = f.read(sample_bytes)
            sample_bytes = len(sample)
            sig_str = (
                http_method + "\n" + http_uri + "\n"
                + self.access_key + "\n" + data_type + "\n"
                + sig_version + "\n" + timestamp
            )
            signature = base64.b64encode(
                hmac.new(
                    self.access_secret.encode("ascii"),
                    sig_str.encode("ascii"),
                    digestmod=hashlib.sha1,
                ).digest()
            ).decode("ascii")
            files = {"sample": ("sample", sample, "audio/mpeg")}
            data = {
                "access_key": self.access_key,
                "sample_bytes": str(sample_bytes),
                "timestamp": timestamp,
                "signature": signature,
                "data_type": data_type,
                "signature_version": sig_version,
            }
            url = f"https://{self.host}{http_uri}"
            resp = requests.post(url, files=files, data=data, timeout=30)
            self.last_result = resp.json()
            return self.last_result
        except Exception as e:
            return {"error": str(e)}

    def format_result(self, result):
        if "error" in result:
            return f"Error: {result['error']}"
        if "status" in result:
            status = result["status"]
            if status.get("code") != 0:
                return f"API Error (code {status.get('code')}): {status.get('msg', 'Unknown')}"
        if "metadata" not in result:
            return "No metadata in response. The song might not be recognized."
        meta = result["metadata"]
        music_list = meta.get("music", [])
        if not music_list:
            return "No matching music found in database."
        output = []
        for i, music in enumerate(music_list[:5], 1):
            title = music.get("title", "Unknown")
            artists = ", ".join(a.get("name", "Unknown") for a in music.get("artists", []))
            album = music.get("album", {}).get("name", "Unknown")
            label = music.get("label", "N/A")
            genre_list = music.get("genres", [])
            genre = genre_list[0].get("name", "N/A") if genre_list else "N/A"
            release_date = music.get("release_date", "N/A")
            score = music.get("score", 0)
            output.append(f"Match #{i}:")
            output.append(f"  Title: {title}")
            output.append(f"  Artists: {artists}")
            output.append(f"  Album: {album}")
            output.append(f"  Label: {label}")
            output.append(f"  Genre: {genre}")
            output.append(f"  Release Date: {release_date}")
            output.append(f"  Match Score: {score}")
            acrid = music.get("acrid", "")
            if acrid:
                output.append(f"  ACR ID: {acrid}")
            ext_meta = music.get("external_metadata", {})
            if ext_meta:
                sp = ext_meta.get("spotify", {})
                if sp:
                    output.append(f"  Spotify ID: {sp.get('track', {}).get('id', 'N/A')}")
                dz = ext_meta.get("deezer", {})
                if dz:
                    output.append(f"  Deezer ID: {dz.get('track', {}).get('id', 'N/A')}")
            output.append("")
        return "\n".join(output)


class ShazamClient:
    def __init__(self):
        self.api_key = ""
        self.rapidapi_key = ""
        self.last_result = None

    def configure(self, api_key="", rapidapi_key=""):
        self.api_key = api_key
        self.rapidapi_key = rapidapi_key

    def is_configured(self):
        return bool(self.rapidapi_key)

    def recognize(self, file_path):
        if not self.is_configured():
            return {"error": "Shazam API not configured (RapidAPI key required)"}
        if not HAS_REQUESTS:
            return {"error": "requests library is required"}
        try:
            with open(file_path, "rb") as f:
                file_data = f.read()
            file_b64 = base64.b64encode(file_data).decode("utf-8")
            url = "https://shazam.p.rapidapi.com/songs/detect"
            payload = {"audio": file_b64}
            headers = {
                "content-type": "application/json",
                "X-RapidAPI-Key": self.rapidapi_key,
                "X-RapidAPI-Host": "shazam.p.rapidapi.com",
            }
            resp = requests.post(url, json=payload, headers=headers, timeout=30)
            self.last_result = resp.json()
            return self.last_result
        except Exception as e:
            return {"error": str(e)}

    def format_result(self, result):
        if "error" in result:
            return f"Error: {result['error']}"
        if isinstance(result, dict) and "title" in result:
            track = result
            output = []
            output.append(f"Title: {track.get('title', 'Unknown')}")
            artist_data = track.get("artists", [{}])
            if isinstance(artist_data, list):
                artists = ", ".join(a.get("name", "Unknown") for a in artist_data)
            else:
                artists = track.get("subtitle", "Unknown")
            output.append(f"Artists: {artists}")
            if "key" in track:
                output.append(f"Track Key: {track['key']}")
            sections = track.get("sections", [])
            for section in sections:
                if section.get("type") == "SONG":
                    for item in section.get("metadata", []):
                        output.append(f"{item.get('title', '')}: {item.get('text', '')}")
            genres = track.get("genres", {})
            if isinstance(genres, dict):
                output.append(f"Genre: {genres.get('primary', 'N/A')}")
            return "\n".join(output)
        if isinstance(result, dict) and "matches" in result:
            output = []
            for match in result.get("matches", []):
                output.append(f"Match ID: {match.get('id', 'N/A')}")
                output.append(f"Score: {match.get('score', 'N/A')}")
            track = result.get("track", {})
            if track:
                output.append(f"Title: {track.get('title', 'N/A')}")
                output.append(f"Subtitle: {track.get('subtitle', 'N/A')}")
            return "\n".join(output) if output else "No match found."
        return json.dumps(result, indent=2)


class MusicaApp:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} - Music Analysis Tool")
        self.root.geometry("1280x800")
        self.root.minsize(1024, 700)
        self.root.configure(bg=BG_COLOR)

        self.analyzer = AudioAnalyzer()
        self.acrcloud = ACRCloudClient()
        self.shazam = ShazamClient()

        self._setup_styles()
        self._build_ui()
        self._center_window()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background=TERTIARY_COLOR, borderwidth=0)
        style.configure("TNotebook.Tab", background=SECONDARY_COLOR, foreground=FG_COLOR,
                        padding=[15, 5], font=("Segoe UI", 10))
        style.map("TNotebook.Tab", background=[("selected", ACCENT_COLOR)], foreground=[("selected", "white")])
        style.configure("TFrame", background=BG_COLOR)
        style.configure("TLabel", background=BG_COLOR, foreground=FG_COLOR, font=("Segoe UI", 10))
        style.configure("TButton", background=ACCENT_COLOR, foreground="white",
                        font=("Segoe UI", 10, "bold"), borderwidth=0, padding=[10, 5])
        style.map("TButton", background=[("active", "#c73a52")])
        style.configure("Success.TButton", background=SUCCESS_COLOR, foreground="white")
        style.map("Success.TButton", background=[("active", "#3db88b")])
        style.configure("Secondary.TButton", background=SECONDARY_COLOR, foreground=FG_COLOR)
        style.map("Secondary.TButton", background=[("active", "#0c2848")])

    def _center_window(self):
        self.root.update_idletasks()
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        self._build_header()
        self._build_toolbar()
        self._build_notebook()
        self._build_statusbar()

    def _build_header(self):
        header = tk.Frame(self.root, bg=BG_COLOR, height=90)
        header.pack(fill="x", padx=20, pady=(15, 5))
        header.pack_propagate(False)

        title_frame = tk.Frame(header, bg=BG_COLOR)
        title_frame.pack(side="left")

        tk.Label(title_frame, text=APP_NAME, font=("Segoe UI", 28, "bold"),
                 bg=BG_COLOR, fg="white").pack(anchor="w")
        tk.Label(title_frame, text=f"Made by {AUTHOR}", font=("Segoe UI", 12),
                 bg=BG_COLOR, fg=ACCENT_COLOR).pack(anchor="w")

        ver_frame = tk.Frame(header, bg=BG_COLOR)
        ver_frame.pack(side="right", anchor="e")
        tk.Label(ver_frame, text=f"v{VERSION}", font=("Segoe UI", 10),
                 bg=BG_COLOR, fg=FG_COLOR).pack()

    def _build_toolbar(self):
        toolbar = tk.Frame(self.root, bg=TERTIARY_COLOR, height=50)
        toolbar.pack(fill="x", padx=20)
        toolbar.pack_propagate(False)

        self.btn_open = tk.Button(toolbar, text="Open Audio File", command=self._open_file,
                                  bg=ACCENT_COLOR, fg="white", font=("Segoe UI", 10, "bold"),
                                  padx=20, pady=5, bd=0, cursor="hand2")
        self.btn_open.pack(side="left", padx=10, pady=5)

        self.btn_analyze = tk.Button(toolbar, text="Analyze", command=self._analyze,
                                     bg=SUCCESS_COLOR, fg="white", font=("Segoe UI", 10, "bold"),
                                     padx=20, pady=5, bd=0, cursor="hand2", state="disabled")
        self.btn_analyze.pack(side="left", padx=5, pady=5)

        self.btn_play = tk.Button(toolbar, text="Play", command=self._preview_play,
                                  bg=SECONDARY_COLOR, fg=FG_COLOR, font=("Segoe UI", 10, "bold"),
                                  padx=15, pady=5, bd=0, cursor="hand2", state="disabled")
        self.btn_play.pack(side="left", padx=5, pady=5)

        self.file_label = tk.Label(toolbar, text="No file loaded", bg=TERTIARY_COLOR,
                                   fg=FG_COLOR, font=("Segoe UI", 10), anchor="w")
        self.file_label.pack(side="left", fill="x", expand=True, padx=15)

        self.progress = ttk.Progressbar(toolbar, mode="determinate", length=200)
        self.progress.pack(side="right", padx=10)

    def _build_notebook(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=10)

        self.tab_overview = ttk.Frame(self.notebook)
        self.tab_tempo_key = ttk.Frame(self.notebook)
        self.tab_waveform = ttk.Frame(self.notebook)
        self.tab_spectrogram = ttk.Frame(self.notebook)
        self.tab_spectral = ttk.Frame(self.notebook)
        self.tab_chroma = ttk.Frame(self.notebook)
        self.tab_audio_id = ttk.Frame(self.notebook)
        self.tab_export = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_overview, text="Overview")
        self.notebook.add(self.tab_tempo_key, text="Tempo & Key")
        self.notebook.add(self.tab_waveform, text="Waveform")
        self.notebook.add(self.tab_spectrogram, text="Spectrogram")
        self.notebook.add(self.tab_spectral, text="Spectral Features")
        self.notebook.add(self.tab_chroma, text="Chroma")
        self.notebook.add(self.tab_audio_id, text="Audio ID")
        self.notebook.add(self.tab_export, text="Export")

        self._build_overview_tab()
        self._build_tempo_key_tab()
        self._build_waveform_tab()
        self._build_spectrogram_tab()
        self._build_spectral_tab()
        self._build_chroma_tab()
        self._build_audio_id_tab()
        self._build_export_tab()

    def _build_statusbar(self):
        status = tk.Frame(self.root, bg=TERTIARY_COLOR, height=25)
        status.pack(fill="x", side="bottom")
        self.status_label = tk.Label(status, text=f"Ready | Made by {AUTHOR}",
                                     bg=TERTIARY_COLOR, fg=FG_COLOR, font=("Segoe UI", 9))
        self.status_label.pack(side="left", padx=10)

    # ---- Overview Tab ----
    def _build_overview_tab(self):
        main = tk.Frame(self.tab_overview, bg=BG_COLOR)
        main.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(main, text="File Information", font=("Segoe UI", 14, "bold"),
                 bg=BG_COLOR, fg="white").pack(anchor="w", pady=(0, 10))

        content = tk.Frame(main, bg=BG_COLOR)
        content.pack(fill="both", expand=True)

        self.info_frame = tk.Frame(content, bg=BG_COLOR)
        self.info_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        self._build_info_grid()

        self.overview_plot_frame = tk.Frame(content, bg=BG_COLOR)
        self.overview_plot_frame.pack(side="right", fill="both", expand=True)

    def _build_info_grid(self):
        for w in self.info_frame.winfo_children():
            w.destroy()
        keys = [
            "File Name", "File Size", "Format", "Duration",
            "Sample Rate", "Channels", "Bit Depth", "BPM", "Key",
        ]
        for i, key in enumerate(keys):
            attr = f"info_{key.lower().replace(' ', '_')}"
            tk.Label(self.info_frame, text=f"{key}:", font=("Segoe UI", 11, "bold"),
                     bg=BG_COLOR, fg=ACCENT_COLOR).grid(row=i, column=0, sticky="w", pady=3, padx=(0, 15))
            lbl = tk.Label(self.info_frame, text="", font=("Segoe UI", 11),
                           bg=BG_COLOR, fg=FG_COLOR, anchor="w")
            lbl.grid(row=i, column=1, sticky="w", pady=3)
            setattr(self, attr, lbl)

    def _update_overview(self):
        info = self.analyzer.get_file_info()
        for key, val in info.items():
            attr = f"info_{key.lower().replace(' ', '_')}"
            if hasattr(self, attr):
                getattr(self, attr).config(text=val)
        summary = self.analyzer.get_summary()
        for k, v in [("info_bpm", "BPM"), ("info_key", "Key")]:
            if hasattr(self, k):
                getattr(self, k).config(text=summary.get(v, "N/A"))

        for w in self.overview_plot_frame.winfo_children():
            w.destroy()
        if HAS_MATPLOTLIB and self.analyzer.y is not None:
            fig = Figure(figsize=(5, 3), dpi=80, facecolor=BG_COLOR)
            ax = fig.add_subplot(111, facecolor=TERTIARY_COLOR)
            time_vec = np.linspace(0, self.analyzer.duration, len(self.analyzer.y))
            ax.plot(time_vec, self.analyzer.y, color=ACCENT_COLOR, linewidth=0.3, alpha=0.8)
            ax.set_xlabel("Time (s)", color=FG_COLOR, fontsize=9)
            ax.set_ylabel("Amplitude", color=FG_COLOR, fontsize=9)
            ax.tick_params(colors=FG_COLOR, labelsize=8)
            for spine in ax.spines.values():
                spine.set_color(FG_COLOR)
            ax.set_title("Waveform Overview", color="white", fontsize=11)
            canvas = FigureCanvasTkAgg(fig, self.overview_plot_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)

    # ---- Tempo & Key Tab ----
    def _build_tempo_key_tab(self):
        main = tk.Frame(self.tab_tempo_key, bg=BG_COLOR)
        main.pack(fill="both", expand=True, padx=10, pady=10)

        left = tk.Frame(main, bg=BG_COLOR)
        left.pack(side="left", fill="y", padx=(0, 20))

        tk.Label(left, text="Tempo Analysis", font=("Segoe UI", 14, "bold"),
                 bg=BG_COLOR, fg="white").pack(anchor="w", pady=(0, 10))

        tempo_frame = tk.Frame(left, bg=BG_COLOR)
        tempo_frame.pack(fill="x", pady=5)
        tk.Label(tempo_frame, text="BPM:", font=("Segoe UI", 12, "bold"),
                 bg=BG_COLOR, fg=ACCENT_COLOR).pack(side="left")
        self.lbl_bpm = tk.Label(tempo_frame, text="-- BPM", font=("Segoe UI", 20, "bold"),
                                bg=BG_COLOR, fg=SUCCESS_COLOR)
        self.lbl_bpm.pack(side="left", padx=15)

        conf_frame = tk.Frame(left, bg=BG_COLOR)
        conf_frame.pack(fill="x", pady=5)
        tk.Label(conf_frame, text="Confidence:", font=("Segoe UI", 11),
                 bg=BG_COLOR, fg=FG_COLOR).pack(side="left")
        self.lbl_bpm_conf = tk.Label(conf_frame, text="--", font=("Segoe UI", 11),
                                     bg=BG_COLOR, fg=FG_COLOR)
        self.lbl_bpm_conf.pack(side="left", padx=10)

        self._add_separator(left)

        tk.Label(left, text="Key Detection", font=("Segoe UI", 14, "bold"),
                 bg=BG_COLOR, fg="white").pack(anchor="w", pady=(10, 10))

        key_frame = tk.Frame(left, bg=BG_COLOR)
        key_frame.pack(fill="x", pady=5)
        tk.Label(key_frame, text="Key:", font=("Segoe UI", 12, "bold"),
                 bg=BG_COLOR, fg=ACCENT_COLOR).pack(side="left")
        self.lbl_key = tk.Label(key_frame, text="--", font=("Segoe UI", 20, "bold"),
                                bg=BG_COLOR, fg=SUCCESS_COLOR)
        self.lbl_key.pack(side="left", padx=15)

        kcf = tk.Frame(left, bg=BG_COLOR)
        kcf.pack(fill="x", pady=5)
        tk.Label(kcf, text="Confidence:", font=("Segoe UI", 11),
                 bg=BG_COLOR, fg=FG_COLOR).pack(side="left")
        self.lbl_key_conf = tk.Label(kcf, text="--", font=("Segoe UI", 11),
                                     bg=BG_COLOR, fg=FG_COLOR)
        self.lbl_key_conf.pack(side="left", padx=10)

        mode_frame = tk.Frame(left, bg=BG_COLOR)
        mode_frame.pack(fill="x", pady=5)
        tk.Label(mode_frame, text="Mode:", font=("Segoe UI", 11),
                 bg=BG_COLOR, fg=FG_COLOR).pack(side="left")
        self.lbl_mode = tk.Label(mode_frame, text="--", font=("Segoe UI", 11),
                                 bg=BG_COLOR, fg=FG_COLOR)
        self.lbl_mode.pack(side="left", padx=10)

        self._add_separator(left)

        tk.Label(left, text="Key Notation Systems", font=("Segoe UI", 14, "bold"),
                 bg=BG_COLOR, fg="white").pack(anchor="w", pady=(10, 10))

        nf = tk.Frame(left, bg=BG_COLOR)
        nf.pack(fill="x", pady=3)
        tk.Label(nf, text="Camelot:", font=("Segoe UI", 11), bg=BG_COLOR, fg=FG_COLOR).pack(side="left")
        self.lbl_camelot = tk.Label(nf, text="--", font=("Segoe UI", 11, "bold"),
                                    bg=BG_COLOR, fg=WARNING_COLOR)
        self.lbl_camelot.pack(side="left", padx=10)

        nf2 = tk.Frame(left, bg=BG_COLOR)
        nf2.pack(fill="x", pady=3)
        tk.Label(nf2, text="Open Key:", font=("Segoe UI", 11), bg=BG_COLOR, fg=FG_COLOR).pack(side="left")
        self.lbl_openkey = tk.Label(nf2, text="--", font=("Segoe UI", 11, "bold"),
                                    bg=BG_COLOR, fg=WARNING_COLOR)
        self.lbl_openkey.pack(side="left", padx=10)

        comp_frame = tk.Frame(left, bg=BG_COLOR)
        comp_frame.pack(fill="x", pady=3)
        tk.Label(comp_frame, text="Alternative:", font=("Segoe UI", 11),
                 bg=BG_COLOR, fg=FG_COLOR).pack(side="left")
        self.lbl_alternative = tk.Label(comp_frame, text="--", font=("Segoe UI", 11),
                                        bg=BG_COLOR, fg=FG_COLOR)
        self.lbl_alternative.pack(side="left", padx=10)

        self.tempo_plot_frame = tk.Frame(main, bg=BG_COLOR)
        self.tempo_plot_frame.pack(side="right", fill="both", expand=True)

    def _build_waveform_tab(self):
        main = tk.Frame(self.tab_waveform, bg=BG_COLOR)
        main.pack(fill="both", expand=True, padx=10, pady=10)

        controls = tk.Frame(main, bg=BG_COLOR)
        controls.pack(fill="x", pady=(0, 10))

        tk.Label(controls, text="Waveform Visualization", font=("Segoe UI", 14, "bold"),
                 bg=BG_COLOR, fg="white").pack(side="left")

        self.waveform_plot_frame = tk.Frame(main, bg=BG_COLOR)
        self.waveform_plot_frame.pack(fill="both", expand=True)

    def _build_spectrogram_tab(self):
        main = tk.Frame(self.tab_spectrogram, bg=BG_COLOR)
        main.pack(fill="both", expand=True, padx=10, pady=10)

        controls = tk.Frame(main, bg=BG_COLOR)
        controls.pack(fill="x", pady=(0, 10))

        tk.Label(controls, text="Spectrogram", font=("Segoe UI", 14, "bold"),
                 bg=BG_COLOR, fg="white").pack(side="left")

        self.spec_plot_frame = tk.Frame(main, bg=BG_COLOR)
        self.spec_plot_frame.pack(fill="both", expand=True)

    def _build_spectral_tab(self):
        main = tk.Frame(self.tab_spectral, bg=BG_COLOR)
        main.pack(fill="both", expand=True, padx=10, pady=10)

        controls = tk.Frame(main, bg=BG_COLOR)
        controls.pack(fill="x", pady=(0, 10))

        tk.Label(controls, text="Spectral Features", font=("Segoe UI", 14, "bold"),
                 bg=BG_COLOR, fg="white").pack(side="left")

        content = tk.Frame(main, bg=BG_COLOR)
        content.pack(fill="both", expand=True)

        left = tk.Frame(content, bg=BG_COLOR, width=300)
        left.pack(side="left", fill="y", padx=(0, 20))
        left.pack_propagate(False)

        self.spectral_labels = {}
        spectral_items = [
            ("Spectral Centroid", "lbl_sc", "Hz"),
            ("Spectral Bandwidth", "lbl_sb", "Hz"),
            ("Spectral Rolloff", "lbl_sr", "Hz"),
            ("Spectral Flatness", "lbl_sf", ""),
            ("Zero Crossing Rate", "lbl_zcr", ""),
            ("RMS Energy", "lbl_rms", ""),
            ("Peak Amplitude", "lbl_peak", ""),
        ]
        for name, attr, unit in spectral_items:
            row = tk.Frame(left, bg=BG_COLOR)
            row.pack(fill="x", pady=4)
            tk.Label(row, text=f"{name}:", font=("Segoe UI", 11, "bold"),
                     bg=BG_COLOR, fg=ACCENT_COLOR).pack(side="left")
            lbl = tk.Label(row, text="--", font=("Segoe UI", 11),
                           bg=BG_COLOR, fg=SUCCESS_COLOR)
            lbl.pack(side="left", padx=10)
            self.spectral_labels[attr] = lbl

        self.spectral_plot_frame = tk.Frame(content, bg=BG_COLOR)
        self.spectral_plot_frame.pack(side="right", fill="both", expand=True)

    def _build_chroma_tab(self):
        main = tk.Frame(self.tab_chroma, bg=BG_COLOR)
        main.pack(fill="both", expand=True, padx=10, pady=10)

        controls = tk.Frame(main, bg=BG_COLOR)
        controls.pack(fill="x", pady=(0, 10))

        tk.Label(controls, text="Chroma Features", font=("Segoe UI", 14, "bold"),
                 bg=BG_COLOR, fg="white").pack(side="left")

        self.chroma_plot_frame = tk.Frame(main, bg=BG_COLOR)
        self.chroma_plot_frame.pack(fill="both", expand=True)

    def _build_audio_id_tab(self):
        main = tk.Frame(self.tab_audio_id, bg=BG_COLOR)
        main.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(main, text="Audio Identification", font=("Segoe UI", 14, "bold"),
                 bg=BG_COLOR, fg="white").pack(anchor="w")

        tk.Label(main, text="Identify if your song is original or uses samples from other songs.",
                 font=("Segoe UI", 10), bg=BG_COLOR, fg=FG_COLOR).pack(anchor="w", pady=(0, 15))

        nb = ttk.Notebook(main)
        nb.pack(fill="both", expand=True)

        acr_frame = ttk.Frame(nb)
        shazam_frame = ttk.Frame(nb)
        nb.add(acr_frame, text="ACRCloud")
        nb.add(shazam_frame, text="Shazam")

        self._build_acrcloud_tab(acr_frame)
        self._build_shazam_tab(shazam_frame)

    def _build_acrcloud_tab(self, parent):
        main = tk.Frame(parent, bg=BG_COLOR)
        main.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(main, text="ACRCloud Configuration", font=("Segoe UI", 12, "bold"),
                 bg=BG_COLOR, fg="white").pack(anchor="w")

        tk.Label(main, text="Get your free API keys at console.acrcloud.com",
                 font=("Segoe UI", 9), bg=BG_COLOR, fg=FG_COLOR).pack(anchor="w", pady=(0, 10))

        cfg = tk.Frame(main, bg=BG_COLOR)
        cfg.pack(fill="x")

        for label, attr, default, show in [
            ("Host:", "acr_host", "identify-eu-west-1.acrcloud.com", False),
            ("Access Key:", "acr_key", "", False),
            ("Access Secret:", "acr_secret", "", True),
        ]:
            row = tk.Frame(cfg, bg=BG_COLOR)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=label, bg=BG_COLOR, fg=FG_COLOR, width=15, anchor="w").pack(side="left")
            entry = tk.Entry(row, bg=TERTIARY_COLOR, fg=FG_COLOR, insertbackground=FG_COLOR,
                             relief="flat", font=("Segoe UI", 10), show="*" if show else "")
            entry.pack(side="left", fill="x", expand=True, ipady=3)
            if default:
                entry.insert(0, default)
            setattr(self, attr, entry)

        btn_row = tk.Frame(main, bg=BG_COLOR)
        btn_row.pack(fill="x", pady=10)

        self.btn_acr_save = tk.Button(btn_row, text="Save Configuration", command=self._save_acr_config,
                                      bg=SECONDARY_COLOR, fg=FG_COLOR, font=("Segoe UI", 10, "bold"),
                                      padx=15, pady=5, bd=0, cursor="hand2")
        self.btn_acr_save.pack(side="left", padx=5)

        self.btn_acr_identify = tk.Button(btn_row, text="Identify with ACRCloud",
                                          command=self._identify_acrcloud,
                                          bg=ACCENT_COLOR, fg="white", font=("Segoe UI", 10, "bold"),
                                          padx=15, pady=5, bd=0, cursor="hand2", state="disabled")
        self.btn_acr_identify.pack(side="left", padx=5)

        self.acr_result = scrolledtext.ScrolledText(main, bg=TERTIARY_COLOR, fg=FG_COLOR,
                                                     insertbackground=FG_COLOR,
                                                     font=("Consolas", 10), relief="flat", height=15)
        self.acr_result.pack(fill="both", expand=True, pady=(5, 0))

    def _build_shazam_tab(self, parent):
        main = tk.Frame(parent, bg=BG_COLOR)
        main.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(main, text="Shazam API Configuration (via RapidAPI)", font=("Segoe UI", 12, "bold"),
                 bg=BG_COLOR, fg="white").pack(anchor="w")

        tk.Label(main, text="Get your API key at rapidapi.com (Shazam API)",
                 font=("Segoe UI", 9), bg=BG_COLOR, fg=FG_COLOR).pack(anchor="w", pady=(0, 10))

        cfg = tk.Frame(main, bg=BG_COLOR)
        cfg.pack(fill="x")

        row1 = tk.Frame(cfg, bg=BG_COLOR)
        row1.pack(fill="x", pady=3)
        tk.Label(row1, text="RapidAPI Key:", bg=BG_COLOR, fg=FG_COLOR, width=15, anchor="w").pack(side="left")
        self.shazam_key = tk.Entry(row1, bg=TERTIARY_COLOR, fg=FG_COLOR, insertbackground=FG_COLOR,
                                   relief="flat", font=("Segoe UI", 10))
        self.shazam_key.pack(side="left", fill="x", expand=True, ipady=3)

        btn_row = tk.Frame(main, bg=BG_COLOR)
        btn_row.pack(fill="x", pady=10)

        self.btn_shazam_save = tk.Button(btn_row, text="Save Configuration",
                                         command=self._save_shazam_config,
                                         bg=SECONDARY_COLOR, fg=FG_COLOR, font=("Segoe UI", 10, "bold"),
                                         padx=15, pady=5, bd=0, cursor="hand2")
        self.btn_shazam_save.pack(side="left", padx=5)

        self.btn_shazam_identify = tk.Button(btn_row, text="Identify with Shazam",
                                             command=self._identify_shazam,
                                             bg=ACCENT_COLOR, fg="white", font=("Segoe UI", 10, "bold"),
                                             padx=15, pady=5, bd=0, cursor="hand2", state="disabled")
        self.btn_shazam_identify.pack(side="left", padx=5)

        self.shazam_result = scrolledtext.ScrolledText(main, bg=TERTIARY_COLOR, fg=FG_COLOR,
                                                       insertbackground=FG_COLOR,
                                                       font=("Consolas", 10), relief="flat", height=15)
        self.shazam_result.pack(fill="both", expand=True, pady=(5, 0))

    def _build_export_tab(self):
        main = tk.Frame(self.tab_export, bg=BG_COLOR)
        main.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(main, text="Export Analysis Report", font=("Segoe UI", 14, "bold"),
                 bg=BG_COLOR, fg="white").pack(anchor="w")

        tk.Label(main, text="Export the full analysis results to a file.",
                 font=("Segoe UI", 10), bg=BG_COLOR, fg=FG_COLOR).pack(anchor="w", pady=(0, 15))

        btn_frame = tk.Frame(main, bg=BG_COLOR)
        btn_frame.pack(fill="x", pady=10)

        self.btn_export_txt = tk.Button(btn_frame, text="Export as TXT",
                                        command=lambda: self._export_report("txt"),
                                        bg=SECONDARY_COLOR, fg=FG_COLOR, font=("Segoe UI", 10, "bold"),
                                        padx=20, pady=8, bd=0, cursor="hand2", state="disabled")
        self.btn_export_txt.pack(side="left", padx=5)

        self.btn_export_csv = tk.Button(btn_frame, text="Export as CSV",
                                        command=lambda: self._export_report("csv"),
                                        bg=SECONDARY_COLOR, fg=FG_COLOR, font=("Segoe UI", 10, "bold"),
                                        padx=20, pady=8, bd=0, cursor="hand2", state="disabled")
        self.btn_export_csv.pack(side="left", padx=5)

        self.btn_export_json = tk.Button(btn_frame, text="Export as JSON",
                                         command=lambda: self._export_report("json"),
                                         bg=SECONDARY_COLOR, fg=FG_COLOR, font=("Segoe UI", 10, "bold"),
                                         padx=20, pady=8, bd=0, cursor="hand2", state="disabled")
        self.btn_export_json.pack(side="left", padx=5)

        self.export_preview = scrolledtext.ScrolledText(main, bg=TERTIARY_COLOR, fg=FG_COLOR,
                                                        insertbackground=FG_COLOR,
                                                        font=("Consolas", 10), relief="flat", height=20)
        self.export_preview.pack(fill="both", expand=True, pady=(10, 0))

        tk.Label(main, text=f"Made by {AUTHOR}", font=("Segoe UI", 9),
                 bg=BG_COLOR, fg=ACCENT_COLOR).pack(anchor="e", pady=(5, 0))

    @staticmethod
    def _add_separator(parent):
        sep = tk.Frame(parent, bg=FG_COLOR, height=1)
        sep.pack(fill="x", pady=10)

    def _set_status(self, message):
        self.status_label.config(text=message)

    def _schedule_progress(self, value, message):
        def task():
            self.progress["value"] = value
            if message:
                self._set_status(message)
        self.root.after(0, task)

    # ---- File Operations ----
    def _open_file(self):
        filetypes = [
            ("Audio Files", "*.mp3 *.wav *.flac *.m4a *.ogg *.aiff *.wma *.aac"),
            ("All Files", "*.*"),
        ]
        path = filedialog.askopenfilename(title="Select an audio file", filetypes=filetypes)
        if not path:
            return
        try:
            self._set_status("Loading file...")
            self.root.update_idletasks()
            self.analyzer.load(path)
            self.file_label.config(text=f"Loaded: {self.analyzer.file_name}")
            self.btn_analyze.config(state="normal")
            self.btn_play.config(state="normal")
            for b in ["btn_export_txt", "btn_export_csv", "btn_export_json",
                       "btn_acr_identify", "btn_shazam_identify"]:
                getattr(self, b).config(state="disabled")
            self._update_overview()
            self._clear_plots()
            self._set_status(f"Loaded: {self.analyzer.file_name} ({self.analyzer._format_size(self.analyzer.file_size)})")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load file:\n{e}")
            self._set_status("Error loading file")

    def _analyze(self):
        if self.analyzer.y is None:
            return
        self.btn_analyze.config(state="disabled")
        self._set_status("Analyzing...")
        thread = threading.Thread(target=self._analyze_thread, daemon=True)
        thread.start()

    def _analyze_thread(self):
        try:
            self.analyzer.analyze_all(progress_callback=self._schedule_progress)
            self.root.after(0, self._on_analysis_complete)
        except Exception as e:
            err_msg = traceback.format_exc()
            self.root.after(0, lambda: self._on_analysis_error(str(e), err_msg))

    def _on_analysis_complete(self):
        self._update_overview()
        self._update_tempo_key()
        self._update_waveform_plot()
        self._update_spectrogram_plot()
        self._update_spectral_features()
        self._update_chroma_plot()
        self._update_export_preview()
        self.btn_analyze.config(state="normal")
        for b in ["btn_export_txt", "btn_export_csv", "btn_export_json"]:
            getattr(self, b).config(state="normal")
        self.btn_acr_identify.config(state="normal" if self.acrcloud.is_configured() else "disabled")
        self.btn_shazam_identify.config(state="normal" if self.shazam.is_configured() else "disabled")
        self.progress["value"] = 100
        self._set_status(f"Analysis complete - {self.analyzer.file_name}")

    def _on_analysis_error(self, msg, trace_str):
        messagebox.showerror("Analysis Error", f"{msg}\n\n{trace_str}")
        self.btn_analyze.config(state="normal")
        self._set_status("Analysis failed")

    def _clear_plots(self):
        for frame in [self.overview_plot_frame, self.tempo_plot_frame,
                      self.waveform_plot_frame, self.spec_plot_frame,
                      self.spectral_plot_frame, self.chroma_plot_frame]:
            for w in frame.winfo_children():
                w.destroy()

    # ---- Update Methods ----
    def _update_tempo_key(self):
        self.lbl_bpm.config(text=self.analyzer.get_bpm_display())
        self.lbl_bpm_conf.config(text=f"{self.analyzer.bpm_confidence * 100:.1f}%")
        self.lbl_key.config(text=self.analyzer.get_key_display())
        self.lbl_key_conf.config(text=f"{self.analyzer.key_confidence * 100:.1f}%")
        self.lbl_mode.config(text=self.analyzer.key_mode.capitalize() if self.analyzer.key_mode else "--")
        self.lbl_camelot.config(text=self.analyzer.camelot_key if self.analyzer.camelot_key else "--")
        self.lbl_openkey.config(text=self.analyzer.open_key if self.analyzer.open_key else "--")
        alt = self._get_alternative_key()
        self.lbl_alternative.config(text=alt if alt else "--")

        for w in self.tempo_plot_frame.winfo_children():
            w.destroy()
        if HAS_MATPLOTLIB and self.analyzer.y is not None:
            fig = Figure(figsize=(6, 4), dpi=80, facecolor=BG_COLOR)
            try:
                result = librosa.beat.beat_track(y=self.analyzer.y, sr=self.analyzer.sr)
                if isinstance(result, (tuple, list)):
                    tempo_val = float(np.asarray(result[0]).item())
                    beats = result[1] if len(result) > 1 else np.array([])
                else:
                    tempo_val = float(result)
                    beats = np.array([])
                if len(beats) > 0:
                    beat_times = librosa.frames_to_time(beats, sr=self.analyzer.sr)
                    ax1 = fig.add_subplot(211, facecolor=TERTIARY_COLOR)
                    onset_env = librosa.onset.onset_strength(y=self.analyzer.y, sr=self.analyzer.sr)
                    times = librosa.times_like(onset_env, sr=self.analyzer.sr)
                    ax1.plot(times, onset_env, color=ACCENT_COLOR, linewidth=0.8, alpha=0.7)
                    ax1.vlines(beat_times, 0, onset_env.max(), color=SUCCESS_COLOR,
                               linewidth=0.5, alpha=0.6, label="Beats")
                    ax1.set_xlabel("Time (s)", color=FG_COLOR, fontsize=9)
                    ax1.set_ylabel("Onset Strength", color=FG_COLOR, fontsize=9)
                    ax1.tick_params(colors=FG_COLOR, labelsize=8)
                    for spine in ax1.spines.values():
                        spine.set_color(FG_COLOR)
                    ax1.set_title(f"Beat Tracking - {tempo_val:.1f} BPM", color="white", fontsize=11)
                    ax1.legend(loc="upper right", facecolor=TERTIARY_COLOR, edgecolor=FG_COLOR,
                               labelcolor=FG_COLOR, fontsize=8)
            except Exception:
                pass
            try:
                chroma = librosa.feature.chroma_cqt(y=self.analyzer.y, sr=self.analyzer.sr)
                chroma_mean = np.mean(chroma, axis=1)
                ax2 = fig.add_subplot(212, facecolor=TERTIARY_COLOR)
                ax2.bar(range(12), chroma_mean, color=ACCENT_COLOR, alpha=0.8,
                        edgecolor=SUCCESS_COLOR, linewidth=0.5)
                ax2.set_xticks(range(12))
                ax2.set_xticklabels(NOTES, color=FG_COLOR, fontsize=9)
                ax2.set_ylabel("Average Chroma", color=FG_COLOR, fontsize=9)
                ax2.tick_params(colors=FG_COLOR, labelsize=8)
                for spine in ax2.spines.values():
                    spine.set_color(FG_COLOR)
                ax2.set_title("Chroma Distribution (Key Profile)", color="white", fontsize=11)
            except Exception:
                pass
            canvas = FigureCanvasTkAgg(fig, self.tempo_plot_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)

    def _update_waveform_plot(self):
        for w in self.waveform_plot_frame.winfo_children():
            w.destroy()
        if HAS_MATPLOTLIB and self.analyzer.y is not None:
            fig = Figure(figsize=(10, 4), dpi=80, facecolor=BG_COLOR)
            ax = fig.add_subplot(111, facecolor=TERTIARY_COLOR)
            time_vec = np.linspace(0, self.analyzer.duration, len(self.analyzer.y))
            ax.plot(time_vec, self.analyzer.y, color=ACCENT_COLOR, linewidth=0.3, alpha=0.8)
            ax.fill_between(time_vec, self.analyzer.y, alpha=0.1, color=ACCENT_COLOR)
            ax.set_xlabel("Time (s)", color=FG_COLOR, fontsize=10)
            ax.set_ylabel("Amplitude", color=FG_COLOR, fontsize=10)
            ax.tick_params(colors=FG_COLOR, labelsize=9)
            for spine in ax.spines.values():
                spine.set_color(FG_COLOR)
            ax.set_title(f"Waveform - {self.analyzer.file_name}", color="white", fontsize=12)
            ax.set_xlim(0, self.analyzer.duration)
            if self.analyzer.beat_frames is not None and len(self.analyzer.beat_frames) > 0:
                beat_times = librosa.frames_to_time(self.analyzer.beat_frames, sr=self.analyzer.sr)
                for bt in beat_times:
                    ax.axvline(x=bt, color=SUCCESS_COLOR, linewidth=0.3, alpha=0.3)
            canvas = FigureCanvasTkAgg(fig, self.waveform_plot_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)

    def _update_spectrogram_plot(self):
        for w in self.spec_plot_frame.winfo_children():
            w.destroy()
        if HAS_MATPLOTLIB and self.analyzer.y is not None:
            fig = Figure(figsize=(10, 5), dpi=80, facecolor=BG_COLOR)
            ax = fig.add_subplot(111)
            D = librosa.amplitude_to_db(np.abs(librosa.stft(self.analyzer.y)), ref=np.max)
            img = librosa.display.specshow(D, sr=self.analyzer.sr, x_axis="time",
                                           y_axis="hz", ax=ax, cmap="magma")
            ax.set_xlabel("Time (s)", color=FG_COLOR, fontsize=10)
            ax.set_ylabel("Frequency (Hz)", color=FG_COLOR, fontsize=10)
            ax.tick_params(colors=FG_COLOR, labelsize=9)
            for spine in ax.spines.values():
                spine.set_color(FG_COLOR)
            ax.set_title("Spectrogram", color="white", fontsize=12)
            cbar = fig.colorbar(img, ax=ax, shrink=0.8)
            cbar.ax.yaxis.set_tick_params(color=FG_COLOR, labelsize=8)
            cbar.outline.set_edgecolor(FG_COLOR)
            plt.setp(plt.getp(cbar.ax, "yticklabels"), color=FG_COLOR)
            canvas = FigureCanvasTkAgg(fig, self.spec_plot_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)

    def _update_spectral_features(self):
        summary = self.analyzer.get_summary()
        mapping = {
            "lbl_sc": "Spectral Centroid",
            "lbl_sb": "Spectral Bandwidth",
            "lbl_sr": "Spectral Rolloff",
            "lbl_sf": "Spectral Flatness",
            "lbl_zcr": "Zero Crossing Rate",
            "lbl_rms": "RMS Energy",
            "lbl_peak": "Peak Amplitude",
        }
        for attr, key in mapping.items():
            if attr in self.spectral_labels and key in summary:
                self.spectral_labels[attr].config(text=summary[key])

        for w in self.spectral_plot_frame.winfo_children():
            w.destroy()
        if HAS_MATPLOTLIB and self.analyzer.y is not None:
            fig = Figure(figsize=(8, 5), dpi=80, facecolor=BG_COLOR)
            try:
                cent = librosa.feature.spectral_centroid(y=self.analyzer.y, sr=self.analyzer.sr)[0]
                bw = librosa.feature.spectral_bandwidth(y=self.analyzer.y, sr=self.analyzer.sr)[0]
                rolloff = librosa.feature.spectral_rolloff(y=self.analyzer.y, sr=self.analyzer.sr)[0]
                times = librosa.times_like(cent, sr=self.analyzer.sr)
                ax = fig.add_subplot(111, facecolor=TERTIARY_COLOR)
                ax.plot(times, cent, color=ACCENT_COLOR, linewidth=1, label="Spectral Centroid", alpha=0.9)
                ax.fill_between(times, cent - bw/2, cent + bw/2, alpha=0.15, color=ACCENT_COLOR, label="Bandwidth")
                ax.plot(times, rolloff, color=SUCCESS_COLOR, linewidth=1, label="Spectral Rolloff", alpha=0.9)
                ax.set_xlabel("Time (s)", color=FG_COLOR, fontsize=10)
                ax.set_ylabel("Frequency (Hz)", color=FG_COLOR, fontsize=10)
                ax.tick_params(colors=FG_COLOR, labelsize=9)
                for spine in ax.spines.values():
                    spine.set_color(FG_COLOR)
                ax.set_title("Spectral Features Over Time", color="white", fontsize=12)
                ax.legend(loc="upper right", facecolor=TERTIARY_COLOR, edgecolor=FG_COLOR,
                          labelcolor=FG_COLOR, fontsize=9)
            except Exception:
                pass
            canvas = FigureCanvasTkAgg(fig, self.spectral_plot_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)

    def _update_chroma_plot(self):
        for w in self.chroma_plot_frame.winfo_children():
            w.destroy()
        if HAS_MATPLOTLIB and self.analyzer.chroma_features is not None:
            fig = Figure(figsize=(10, 4), dpi=80, facecolor=BG_COLOR)
            ax = fig.add_subplot(111)
            img = librosa.display.specshow(self.analyzer.chroma_features, sr=self.analyzer.sr,
                                           x_axis="time", y_axis="chroma", ax=ax, cmap="coolwarm")
            ax.set_xlabel("Time (s)", color=FG_COLOR, fontsize=10)
            ax.set_ylabel("Pitch Class", color=FG_COLOR, fontsize=10)
            ax.tick_params(colors=FG_COLOR, labelsize=9)
            for spine in ax.spines.values():
                spine.set_color(FG_COLOR)
            ax.set_title("Chromagram", color="white", fontsize=12)
            cbar = fig.colorbar(img, ax=ax, shrink=0.8)
            cbar.ax.yaxis.set_tick_params(color=FG_COLOR, labelsize=8)
            cbar.outline.set_edgecolor(FG_COLOR)
            plt.setp(plt.getp(cbar.ax, "yticklabels"), color=FG_COLOR)
            canvas = FigureCanvasTkAgg(fig, self.chroma_plot_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)

    def _update_export_preview(self):
        report = self._generate_report_text()
        self.export_preview.delete(1.0, tk.END)
        self.export_preview.insert(1.0, report)

    def _get_alternative_key(self):
        if not self.analyzer.key:
            return ""
        idx = NOTES.index(self.analyzer.key)
        if self.analyzer.key_mode == "major":
            rel_minor = NOTES[(idx + 9) % 12]
            return f"{rel_minor}m (relative minor)"
        else:
            rel_major = NOTES[(idx + 3) % 12]
            return f"{rel_major} (relative major)"

    # ---- Audio ID Methods ----
    def _save_acr_config(self):
        self.acrcloud.configure(
            self.acr_host.get().strip(),
            self.acr_key.get().strip(),
            self.acr_secret.get().strip(),
        )
        if not self.acrcloud.is_configured():
            messagebox.showwarning("Warning", "Please fill in all ACRCloud fields")
            return
        self.btn_acr_identify.config(state="normal" if self.analyzer.analyzed else "disabled")
        self._set_status("ACRCloud configuration saved")

    def _save_shazam_config(self):
        key = self.shazam_key.get().strip()
        if not key:
            messagebox.showwarning("Warning", "Please enter your RapidAPI key")
            return
        self.shazam.configure(rapidapi_key=key)
        self.btn_shazam_identify.config(state="normal" if self.analyzer.analyzed else "disabled")
        self._set_status("Shazam configuration saved")

    def _identify_acrcloud(self):
        if not self.analyzer.file_path or not self.acrcloud.is_configured():
            return
        self.acr_result.delete(1.0, tk.END)
        self.acr_result.insert(1.0, "Identifying with ACRCloud...")
        self._set_status("Identifying with ACRCloud...")
        threading.Thread(target=self._identify_acrcloud_thread, daemon=True).start()

    def _identify_acrcloud_thread(self):
        try:
            result = self.acrcloud.recognize(self.analyzer.file_path)
            formatted = self.acrcloud.format_result(result)
            self.root.after(0, lambda: self._display_acr_result(formatted))
        except Exception as e:
            self.root.after(0, lambda: self._display_acr_result(f"Error: {e}"))

    def _display_acr_result(self, text):
        self.acr_result.delete(1.0, tk.END)
        self.acr_result.insert(1.0, text)
        self._set_status("ACRCloud identification complete")

    def _identify_shazam(self):
        if not self.analyzer.file_path or not self.shazam.is_configured():
            return
        self.shazam_result.delete(1.0, tk.END)
        self.shazam_result.insert(1.0, "Identifying with Shazam...")
        self._set_status("Identifying with Shazam...")
        threading.Thread(target=self._identify_shazam_thread, daemon=True).start()

    def _identify_shazam_thread(self):
        try:
            result = self.shazam.recognize(self.analyzer.file_path)
            formatted = self.shazam.format_result(result)
            self.root.after(0, lambda: self._display_shazam_result(formatted))
        except Exception as e:
            self.root.after(0, lambda: self._display_shazam_result(f"Error: {e}"))

    def _display_shazam_result(self, text):
        self.shazam_result.delete(1.0, tk.END)
        self.shazam_result.insert(1.0, text)
        self._set_status("Shazam identification complete")

    # ---- Export Methods ----
    def _generate_report_text(self):
        lines = []
        lines.append("=" * 60)
        lines.append(f"  {APP_NAME} - Music Analysis Report")
        lines.append(f"  Made by {AUTHOR}")
        lines.append("=" * 60)
        lines.append("")
        if self.analyzer.file_path:
            info = self.analyzer.get_file_info()
            for k, v in info.items():
                lines.append(f"{k}: {v}")
            lines.append("")
            lines.append("-" * 40)
            lines.append("  TEMPO & KEY")
            lines.append("-" * 40)
            lines.append(f"BPM: {self.analyzer.bpm:.1f}")
            lines.append(f"BPM Confidence: {self.analyzer.bpm_confidence * 100:.1f}%")
            lines.append(f"Key: {self.analyzer.get_key_display()}")
            lines.append(f"Key Confidence: {self.analyzer.key_confidence * 100:.1f}%")
            lines.append(f"Mode: {self.analyzer.key_mode.capitalize()}")
            lines.append(f"Camelot Key: {self.analyzer.camelot_key}")
            lines.append(f"Open Key: {self.analyzer.open_key}")
            alt = self._get_alternative_key()
            if alt:
                lines.append(f"Alternative: {alt}")
            lines.append("")
            lines.append("-" * 40)
            lines.append("  SPECTRAL FEATURES")
            lines.append("-" * 40)
            summary = self.analyzer.get_summary()
            for key in ["Spectral Centroid", "Spectral Bandwidth", "Spectral Rolloff",
                        "Spectral Flatness", "Zero Crossing Rate", "RMS Energy", "Peak Amplitude"]:
                if key in summary:
                    lines.append(f"{key}: {summary[key]}")
            lines.append("")
            lines.append("-" * 40)
            lines.append("  LOUDNESS & DYNAMICS")
            lines.append("-" * 40)
            db_peak = 20 * np.log10(self.analyzer.peak_amplitude + 1e-10)
            db_rms = 20 * np.log10(self.analyzer.rms_energy + 1e-10)
            lines.append(f"Peak Amplitude: {self.analyzer.peak_amplitude:.4f} ({db_peak:.1f} dB)")
            lines.append(f"RMS Energy: {self.analyzer.rms_energy:.4f} ({db_rms:.1f} dB)")
            lines.append(f"Dynamic Range: {db_peak - db_rms:.1f} dB")
            lines.append("")
            lines.append("-" * 40)
            lines.append("  MFCC (First 13 Coefficients)")
            lines.append("-" * 40)
            if len(self.analyzer.mfcc_mean) > 0:
                for i, val in enumerate(self.analyzer.mfcc_mean):
                    lines.append(f"  MFCC[{i+1:02d}]: {val:.4f}")
            lines.append("")
            if self.analyzer.beat_frames is not None:
                lines.append(f"Total Beats Detected: {len(self.analyzer.beat_frames)}")
                lines.append("")
        lines.append("=" * 60)
        lines.append(f"  Generated by {APP_NAME} v{VERSION}")
        lines.append(f"  Made by {AUTHOR}")
        lines.append("=" * 60)
        return "\n".join(lines)

    def _export_report(self, fmt):
        if not self.analyzer.analyzed:
            messagebox.showwarning("Warning", "Please analyze a file first")
            return
        default_name = os.path.splitext(self.analyzer.file_name)[0]
        if fmt == "txt":
            path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt")],
                initialfile=f"{default_name}_analysis.txt",
            )
            if path:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(self._generate_report_text())
                self._set_status(f"Report exported to {path}")
        elif fmt == "csv":
            path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv")],
                initialfile=f"{default_name}_analysis.csv",
            )
            if path:
                summary = self.analyzer.get_summary()
                info = self.analyzer.get_file_info()
                with open(path, "w", newline="", encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerow(["Parameter", "Value"])
                    for key, val in info.items():
                        writer.writerow([key, val])
                    for key, val in summary.items():
                        writer.writerow([key, val])
                    alt = self._get_alternative_key()
                    if alt:
                        writer.writerow(["Alternative Key", alt])
                    db_val = f"{20 * np.log10(self.analyzer.peak_amplitude + 1e-10) - 20 * np.log10(self.analyzer.rms_energy + 1e-10):.1f}"
                    writer.writerow(["Dynamic Range (dB)", db_val])
                self._set_status(f"Report exported to {path}")
        elif fmt == "json":
            path = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json")],
                initialfile=f"{default_name}_analysis.json",
            )
            if path:
                info = self.analyzer.get_file_info()
                summary = self.analyzer.get_summary()
                mfcc_list = self.analyzer.mfcc_mean.tolist() if len(self.analyzer.mfcc_mean) > 0 else []
                data = {
                    "app": APP_NAME,
                    "version": VERSION,
                    "author": AUTHOR,
                    "file_info": info,
                    "analysis": summary,
                    "mfcc": mfcc_list,
                    "alternative_key": self._get_alternative_key(),
                    "generated_by": f"{APP_NAME} v{VERSION} - Made by {AUTHOR}",
                }
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2)
                self._set_status(f"Report exported to {path}")

    # ---- Audio Preview ----
    def _preview_play(self):
        if self.analyzer.y is None:
            return
        try:
            import pygame
            if not getattr(self, "_pygame_init", False):
                pygame.mixer.init(frequency=self.analyzer.sr)
                self._pygame_init = True

            import tempfile
            import soundfile as sf_tmp
            tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
            tmp_path = tmp.name
            tmp.close()
            sf_tmp.write(tmp_path, self.analyzer.y, self.analyzer.sr)
            pygame.mixer.music.load(tmp_path)
            pygame.mixer.music.play()
            self._set_status(f"Playing: {self.analyzer.file_name}")
            self.btn_play.config(text="Stop", command=lambda: self._stop_playback(tmp_path))
        except ImportError:
            messagebox.showinfo("Info", "Install pygame for playback: pip install pygame")
        except Exception as e:
            messagebox.showerror("Playback Error", str(e))

    def _stop_playback(self, tmp_path=None):
        try:
            import pygame
            pygame.mixer.music.stop()
            self.btn_play.config(text="Play", command=self._preview_play)
            self._set_status("Playback stopped")
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.unlink(tmp_path)
                except Exception:
                    pass
        except Exception:
            pass

    def run(self):
        self.root.mainloop()


def check_dependencies():
    missing = []
    for name, has in [("librosa", HAS_LIBROSA), ("matplotlib", HAS_MATPLOTLIB),
                       ("soundfile", HAS_SOUNDFILE), ("requests", HAS_REQUESTS),
                       ("Pillow", HAS_PIL)]:
        if not has:
            missing.append(name)
    return missing


def main():
    missing = check_dependencies()
    if missing:
        print(f"  {APP_NAME} - Music Analysis Tool")
        print(f"  Made by {AUTHOR}")
        print()
        print("  Missing dependencies:")
        for dep in missing:
            print(f"    - {dep}")
        print()
        print("  Install with: pip install {' '.join(missing)}")
        print("  Or: pip install -r requirements.txt")
        print()
        input("  Press Enter to exit...")
        return

    root = tk.Tk()
    app = MusicaApp(root)
    app.run()


if __name__ == "__main__":
    main()
