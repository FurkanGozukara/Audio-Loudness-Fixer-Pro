<!-- SECOURSES:START -->
<div align="center">

# Audio Loudness Fixer Pro: Normalize Audio to -14 LUFS for YouTube

**Python tools by SECourses that even out quiet and loud parts, set audio to -14 LUFS for YouTube and hold peaks at -1 dBFS.**

<a href="https://www.patreon.com/c/SECourses"><img src="https://img.shields.io/badge/Patreon-Get%20the%20files-F96854?style=for-the-badge&amp;logo=patreon&amp;logoColor=white" alt="SECourses on Patreon"></a>
<a href="https://furkangozukara.com/"><img src="https://img.shields.io/badge/Guide-furkangozukara.com-0EA5E9?style=for-the-badge&amp;logo=readthedocs&amp;logoColor=white" alt="Guide on furkangozukara.com"></a>
<a href="https://www.youtube.com/@SECourses"><img src="https://img.shields.io/badge/YouTube-SECourses-C50C0C?style=for-the-badge&amp;logo=youtube&amp;logoColor=white" alt="SECourses video tutorial on YouTube"></a>
<a href="https://discord.com/servers/software-engineering-courses-secourses-772774097734074388"><img src="https://img.shields.io/badge/Discord-Community-5865F2?style=for-the-badge&amp;logo=discord&amp;logoColor=white" alt="SECourses Discord community"></a>

</div>

> [!IMPORTANT]
> **Made for SECourses Patreon members.** Our own 1-click installers, apps and updates are on Patreon: **[SECourses on Patreon](https://www.patreon.com/c/SECourses)**
>
> Not a member, or want to use it in another way? Ask me through [the About page of furkangozukara.com](https://furkangozukara.com/about/).

Audio Loudness Fixer Pro compresses the loud parts, raises the quiet ones, sets the whole file to a target loudness and limits the peaks. It reads FLAC, WAV or MP3 and writes a FLAC file that you put back into your video editor.

It suits lectures, podcasts, voice recordings and tutorial videos, where viewers should not have to change the volume. Separate scripts measure loudness, clipping, noise, hum and the difference between the original and the result.

## What you get

- One command: `python fix_audio_loudness_fast.py` turns `input.flac` into `output.flac`
- Target loudness, compression ratio, gain and peak limit can be changed in the script
- Uses all CPU cores and needs no graphics card
- `analyze_output.py` checks the loudness and the peaks of the result
- `analyze_noise.py` looks for hiss, rumble and 50 or 60 Hz mains hum

## 📖 Guides on furkangozukara.com

- [Voice, Text-to-Speech, Transcription and Music AI](https://furkangozukara.com/topics/voice-tts-music/): Ultimate TTS and voice cloning, IndexTTS, RVC, Whisper-WebUI transcription, ACE-Step and LeVo song generators, MMAudio and other audio apps.
- [Best Local TTS Voice Cloning in 2026 With IndexTTS 2.5, OmniVoice and AuK](https://furkangozukara.com/guides/best-local-tts-voice-cloning/): Best local TTS voice cloning 2026 options compared, with IndexTTS 2.5, OmniVoice and AuK for cloning and training, RVC for conversion, and GPUs from 6 GB.
- [AI Text to Speech (TTS), Voice Cloning & Speech to Text Tutorials](https://furkangozukara.com/playlists/tts-tutorials/): Generate natural speech from text and clone a voice from a short sample on your own PC.
- [AI Music & Song Generation Tutorials: ACE-Step, LeVo and More](https://furkangozukara.com/playlists/music-and-song-generation-ai-models/): Make full songs with vocals and lyrics using local AI music generators on your own PC.

## 🧩 Related SECourses apps and posts

- **[Ultimate TTS: Voice Cloning & Training App With IndexTTS 2.5 & OmniVoice](https://www.patreon.com/posts/139297407)**: Ultimate Text to Speech Generator clones any voice from a short clip and trains your own voice; IndexTTS 2.5 made 31 s of speech in 18 s on an RTX 5090. ([guide](https://furkangozukara.com/apps/ultimate-tts-voice-cloning-training-app-with-indextts-2-5-omnivoice/))
- **[Whisper-WebUI Premium: Fast Speech to Text Transcription App, 1-Click](https://www.patreon.com/posts/145395299)**: Whisper-WebUI Premium turns video or audio into subtitles in 100 languages; its INT8 engine transcribed a 1 hour 29 minute lecture in 32 seconds. ([guide](https://furkangozukara.com/apps/whisper-webui-premium-fast-speech-to-text-transcription-app-1-click/))
- **[ACE-Step 1.5 XL Premium: Music & Song Generator With 1-Click Install](https://www.patreon.com/posts/157675060)**: ACE-Step 1.5 XL Premium generates full songs locally with the Turbo, SFT and Base models; the V8 INT8 update makes SFT and Base songs up to 1.9x faster. ([guide](https://furkangozukara.com/apps/ace-step-1-5-xl-premium-music-song-generator-with-1-click-install/))
- **[RVC WebUI Premium: 1-Click Voice Conversion and Training App](https://www.patreon.com/posts/149104996)**: RVC WebUI Premium converts and trains voices, with real-time microphone voice changing, voice merging and batch folder processing, using under 4 GB VRAM. ([guide](https://furkangozukara.com/apps/rvc-webui-premium-1-click-voice-conversion-and-training-app/))

## ❓ Questions and answers

**What loudness should audio for YouTube have?**

-14 LUFS is the target that this tool uses for YouTube, with peaks at or below -1 dBFS.

**How do I fix a video whose sound is quiet in some parts and loud in others?**

Export the sound as `input.flac`, run `python fix_audio_loudness_fast.py`, and put `output.flac` back into the video editor.

**Can I use it for podcasts?**

Yes. Set `target_lufs` to -16 in the script. A table with the targets of other platforms is below.

## 🔗 SECourses links

[Patreon](https://www.patreon.com/c/SECourses) · [furkangozukara.com](https://furkangozukara.com/) · [YouTube](https://www.youtube.com/@SECourses) · [Discord](https://discord.com/servers/software-engineering-courses-secourses-772774097734074388) · [Stable Diffusion and generative AI hub](https://github.com/FurkanGozukara/Stable-Diffusion) · [About Dr. Furkan Gözükara](https://furkangozukara.com/about/)

---

<!-- SECOURSES:END -->

# Audio Loudness Optimizer for YouTube

> **Professional audio processing toolkit to optimize your audio for YouTube with consistent loudness, no clipping, and broadcast-quality results.**

[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🎯 Overview

This toolkit automatically processes audio files to meet YouTube's loudness standards (-14 LUFS) while ensuring consistent volume throughout your content. Perfect for podcasters, content creators, and video producers who want professional-sounding audio without expensive software or manual tweaking.

### Key Features

✅ **YouTube-Optimized** - Automatically normalizes to -14 LUFS (YouTube standard)  
✅ **Consistent Loudness** - Eliminates loud/quiet jumps throughout your audio  
✅ **Multi-Threaded Processing** - Uses all CPU cores for 3-5x faster processing  
✅ **Real-Time Progress Tracking** - Visual progress bars show processing status  
✅ **Lossless Quality** - Supports FLAC/WAV for zero quality loss  
✅ **Noise Analysis** - Detects and identifies background noise, hiss, hum, and rumble  
✅ **No Clipping** - Intelligent limiting prevents distortion  
✅ **Broadcast Quality** - Professional dynamic range compression  

## 📊 What It Does

**Before Processing:**
- Inconsistent loudness (quiet dialogue, loud music)
- Dynamic range too high (76+ dB)
- Peaks too low or too high
- Viewer constantly adjusting volume

**After Processing:**
- Consistent -14 LUFS throughout (YouTube standard)
- Controlled dynamic range (~67 dB)
- Safe peak levels (-1 dBFS)
- Professional broadcast quality
- Viewer never touches volume knob

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/audio-loudness-optimizer.git
cd audio-loudness-optimizer

# Install dependencies
pip install -r requirements.txt
```

### 2. Basic Usage

```bash
# Place your audio file as input.flac (or input.wav, input.mp3)
# Then run the fast processor:
python fix_audio_loudness_fast.py

# Output will be saved as output.flac
```

### 3. Verify Results

```bash
# Check if processing was successful
python analyze_output.py
```

That's it! Your `output.flac` is now optimized for YouTube.

## 📋 Requirements

### System Requirements
- **OS**: Windows, macOS, or Linux
- **Python**: 3.7 or higher
- **RAM**: 4GB minimum (8GB+ recommended for long audio files)
- **CPU**: Multi-core processor (more cores = faster processing)

### Python Dependencies

```txt
librosa>=0.9.0
soundfile>=0.11.0
scipy>=1.7.0
numpy>=1.21.0
matplotlib>=3.4.0
pyloudnorm>=0.1.0
tqdm>=4.62.0
```

Install all at once:
```bash
pip install librosa soundfile scipy numpy matplotlib pyloudnorm tqdm
```

## 📖 Detailed Usage Guide

### Processing Audio

#### Fast Processing (Recommended)

```bash
python fix_audio_loudness_fast.py
```

**Features:**
- Multi-threaded processing (uses all CPU cores)
- Real-time progress bars
- 3-5x faster than basic version
- Automatic optimization for your hardware

**Expected Processing Time:**
- 60-minute audio: ~30-60 seconds
- 120-minute audio: ~1-2 minutes

#### Basic Processing

```bash
python fix_audio_loudness.py
```

Single-threaded version without progress bars. Slower but simpler.

### Analyzing Audio

#### Quick Analysis

```bash
python analyze_output.py
```

Provides instant feedback:
- Peak levels
- Loudness (LUFS)
- Clipping detection
- YouTube readiness check

#### Detailed Analysis

```bash
python analyze_audio.py
```

Comprehensive analysis including:
- Full frequency spectrum
- Waveform visualization
- Loudness over time graph
- Dynamic range analysis
- Crest factor
- All metrics for broadcast standards

**Generates:**
- `waveform.png` - Visual representation of audio
- `spectrum.png` - Frequency analysis
- `loudness_over_time.png` - Loudness consistency graph

#### Noise Analysis

```bash
python analyze_noise.py
```

Detects and analyzes:
- Background noise levels
- High-frequency hiss
- Mains hum (50Hz/60Hz)
- Low-frequency rumble
- Signal-to-Noise Ratio (SNR)
- Speech quality assessment

**Generates:**
- `noise_spectrum_analysis.png` - Detailed noise frequency analysis

### Quality Comparison

```bash
python compare_audio_quality.py
```

Compare original vs processed audio:
- Frequency response differences
- Signal-to-difference ratio
- Artifact detection
- Quality verification

## 🎛️ Configuration

### Default Settings

The scripts use these optimized defaults (editable in the script):

```python
target_lufs = -14              # YouTube standard
compression_threshold = -20    # Start compressing above -20 dB
compression_ratio = 4          # 4:1 compression ratio (moderate)
makeup_gain = 8                # Boost after compression
limiter_ceiling = -1.0         # Maximum peak level (prevents clipping)
```

### Platform-Specific Targets

Edit `target_lufs` in the script for other platforms:

| Platform | Recommended LUFS |
|----------|-----------------|
| YouTube | -14 LUFS |
| Spotify | -14 LUFS |
| Apple Music | -16 LUFS |
| Amazon Music | -14 LUFS |
| Tidal | -14 LUFS |
| Podcast | -16 to -19 LUFS |
| Broadcast TV | -23 LUFS |

### Custom Settings Example

```python
# For podcasts (more conservative)
settings = {
    'target_lufs': -16,
    'compression_ratio': 3,
    'makeup_gain': 6
}

# For music (less compression)
settings = {
    'target_lufs': -14,
    'compression_ratio': 2,
    'makeup_gain': 4
}
```

## 📁 File Structure

```
audio-loudness-optimizer/
│
├── fix_audio_loudness_fast.py    # Fast multi-threaded processor (RECOMMENDED)
├── fix_audio_loudness.py         # Basic single-threaded processor
├── analyze_output.py              # Quick quality check
├── analyze_audio.py               # Detailed analysis with visualizations
├── analyze_noise.py               # Noise detection and analysis
├── compare_audio_quality.py       # Before/after comparison
│
├── requirements.txt               # Python dependencies
├── README.md                      # This file
├── README_AUDIO_PROCESSING.txt    # Technical documentation
├── READY_TO_USE.txt              # Quick reference guide
│
├── input.flac                     # Your input audio (place here)
└── output.flac                    # Processed output (generated)
```

## 🎬 Workflow Example

### Complete YouTube Video Production Workflow

```bash
# Step 1: Export audio from your video editor
# Save as: input.flac (lossless quality)

# Step 2: Analyze original audio (optional but recommended)
python analyze_audio.py

# Step 3: Process audio for YouTube
python fix_audio_loudness_fast.py

# Step 4: Verify results
python analyze_output.py

# Step 5: Check for noise issues (optional)
python analyze_noise.py

# Step 6: Import output.flac back into your video editor
# (DaVinci Resolve, Premiere Pro, Final Cut Pro, etc.)

# Step 7: Export final video and upload to YouTube!
```

### Example Output

```
================================================================================
  FAST AUDIO PROCESSOR WITH PROGRESS TRACKING
================================================================================

⚙️  SETTINGS:
  • Multi-core processing: 8 CPU cores
  • Vectorized operations: Enabled
  • Target loudness: -14 LUFS (YouTube standard)
  • Format: Lossless 24-bit FLAC

================================================================================
  PROCESSING STAGES
================================================================================

1. Loading: input.flac
   File size: 257.52 MB
   Loading [████████████████████] 100%
   ✓ Loaded: 6750.7s, 48000Hz, 2ch

2. Quick analysis...
   Peak: -1.08 dBFS
   Loudness range: 21.91 dB (Std: 2.58 dB)

3. Compressing with 8 CPU cores...
   Progress [████████████████] 8/8
   ✓ Range: 21.91 dB → 16.84 dB
   ✓ Variation: 2.58 dB → 1.87 dB

4. Normalizing...
   Current: -28.12 LUFS → Target: -14 LUFS
   ✓ Adjusted by 13.88 dB

5. Limiting...

6. Final check...
   Peak: -1.08 → -1.24 dBFS
   ✓ No clipping

7. Exporting to output.flac...
   Writing [████████████████████] 100%
   ✓ Saved: 1236.09 MB

================================================================================
  SUCCESS!
================================================================================

⏱️  Processing time: 1m 45s

📁 Output file: output.flac
   ✓ Lossless 24-bit FLAC
   ✓ Optimized for YouTube (-14 LUFS)
   ✓ Consistent loudness throughout
   ✓ No clipping or distortion
```

## 📊 Technical Details

### What Happens During Processing

1. **Dynamic Range Compression**
   - Reduces volume differences between quiet and loud parts
   - Makes quiet sections audible without making loud parts overwhelming
   - Uses envelope-following compressor with configurable attack/release

2. **LUFS Normalization**
   - Measures perceived loudness (not just peak levels)
   - Adjusts overall volume to match target (-14 LUFS for YouTube)
   - Uses ITU-R BS.1770-4 standard

3. **Brick-Wall Limiting**
   - Prevents any clipping or distortion
   - Sets absolute ceiling at -1 dBFS
   - Uses soft-clipping algorithm for transparent limiting

4. **Quality Preservation**
   - Lossless processing (FLAC format)
   - Maintains stereo imaging
   - Preserves frequency response
   - No artifacts or noise added

### Performance Optimizations

- **Multi-threading**: Splits audio into chunks processed in parallel
- **Vectorization**: Uses NumPy for fast array operations (no Python loops)
- **Efficient Filtering**: Uses scipy.ndimage for optimized DSP
- **Smart Caching**: Minimizes memory allocation

## 🎓 Understanding the Metrics

### LUFS (Loudness Units Full Scale)
- Industry standard for measuring perceived loudness
- Accounts for how humans hear (not just technical volume)
- YouTube normalizes all content to -14 LUFS
- Spotify also uses -14 LUFS

### Dynamic Range
- Difference between quietest and loudest parts
- 60+ dB = Excellent (natural, dynamic)
- 30-60 dB = Good (controlled, broadcast quality)
- <30 dB = Over-compressed (may sound "squashed")

### Peak Level
- Highest volume point in the audio
- Should be at or below -1 dBFS to avoid clipping
- -3 to -1 dBFS = Safe and loud
- 0 dBFS or above = Clipping/distortion

### Crest Factor
- Ratio between peak and average levels
- Higher = More dynamic
- Lower = More compressed
- 10-15 dB = Good for broadcast

## ❓ FAQ

### Q: Will this reduce audio quality?

**A:** No! The processing uses lossless formats (FLAC) and professional algorithms. The only changes are:
- Volume adjustments (reversible)
- Dynamic range control (improves consistency)
- Peak limiting (prevents distortion)

No noise is added, no frequencies are changed, no artifacts are introduced.

### Q: My file is MP3/WAV, not FLAC. Can I still use this?

**A:** Yes! The scripts automatically detect and load MP3, WAV, FLAC, and other formats. However, for best quality:
1. Use WAV or FLAC as input (lossless)
2. Process with these scripts (output as FLAC)
3. Import into video editor
4. Export video (encoder will compress to AAC/MP3 automatically)

### Q: Processing is slow, how can I speed it up?

**A:** Use `fix_audio_loudness_fast.py` instead of the basic version. It's 3-5x faster because it:
- Uses all CPU cores
- Employs vectorized operations
- Optimizes memory usage

### Q: Will YouTube reduce my audio volume after upload?

**A:** If your audio is at -14 LUFS, YouTube will NOT change it! That's the whole point - you control the loudness instead of YouTube's algorithm doing it inconsistently.

### Q: Can I use this for music instead of speech?

**A:** Yes! The scripts work for any audio content. For music, you might want to:
- Reduce compression ratio (2-3 instead of 4)
- Lower makeup gain (4-6 dB instead of 8)
- This preserves more dynamics

### Q: Does this work with stereo audio?

**A:** Yes! Stereo is fully preserved. Both left and right channels are processed while maintaining:
- Stereo imaging
- Panning information
- Spatial audio characteristics

### Q: How do I know if my audio has noise that should be removed?

**A:** Run `python analyze_noise.py` - it will detect:
- Background hiss
- Mains hum (50/60Hz)
- Low-frequency rumble
- General noise floor

If issues are found, it will recommend noise reduction.

## 🔧 Troubleshooting

### "ModuleNotFoundError: No module named 'librosa'"

```bash
pip install librosa soundfile scipy numpy matplotlib pyloudnorm tqdm
```

### "File not found: input.flac"

Make sure your input file is named exactly `input.flac` and is in the same folder as the scripts.

### "Out of memory" error

For very long audio files (>3 hours), you might need more RAM. Solutions:
1. Close other applications
2. Process audio in shorter segments
3. Use a computer with more RAM

### No progress bars showing

The `tqdm` library might not work in all terminals. Try:
```bash
# Use the basic version (no progress bars)
python fix_audio_loudness.py
```

### Output file is huge

FLAC is lossless but compressed (like ZIP for audio). When you export your final video:
- Video editor will re-encode to AAC or MP3
- Final video file will be much smaller
- This is normal and preserves quality

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests
- Improve documentation

## 📄 License

This project is licensed under the MIT License - see below for details:

```
MIT License

Copyright (c) 2024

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
```

## 🌟 Acknowledgments

This toolkit uses these excellent open-source libraries:
- **librosa** - Audio analysis and processing
- **soundfile** - Audio file I/O
- **pyloudnorm** - ITU-R BS.1770-4 loudness measurement
- **scipy** - Signal processing algorithms
- **numpy** - Numerical computing
- **matplotlib** - Visualization
- **tqdm** - Progress bars

## 📞 Support

If you find this tool helpful, please ⭐ star the repository!

For questions or issues:
- Open an issue on GitHub
- Check existing issues for solutions
- Read the documentation files (README_AUDIO_PROCESSING.txt, READY_TO_USE.txt)

## 🎯 Use Cases

Perfect for:
- 🎥 YouTube content creators
- 🎙️ Podcasters
- 📺 Video editors
- 🎵 Musicians publishing online
- 📢 Educators creating video courses
- 🎬 Independent filmmakers
- 📻 Internet radio producers
- 🎮 Gaming streamers
- 📱 Social media content creators

## 🚀 Future Features

Planned improvements:
- [ ] GUI interface for non-technical users
- [ ] Batch processing multiple files
- [ ] Real-time audio preview
- [ ] Automatic noise reduction
- [ ] Preset profiles (Podcast, Music, Voiceover, etc.)
- [ ] Integration with video editing software
- [ ] Cloud processing option
- [ ] Mobile app version

---

**Made with ❤️ for content creators everywhere**

*If you find this tool useful, consider giving it a ⭐ on GitHub!*

