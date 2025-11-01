import numpy as np
import matplotlib.pyplot as plt
from scipy import signal
import os
import sys

def load_audio(filename):
    """Load audio file using librosa (faster for MP3)"""
    try:
        print("  Attempting to load with librosa...")
        import librosa
        
        # Load audio (this is much faster than pydub)
        samples, sample_rate = librosa.load(filename, sr=None, mono=False)
        
        # Check if stereo
        if len(samples.shape) == 2:
            channels = samples.shape[0]
            samples = samples.T  # Transpose to (n_samples, n_channels)
        else:
            channels = 1
            
        duration = len(samples) / sample_rate
        
        print(f"  [OK] Loaded successfully with librosa")
        return samples, sample_rate, duration, channels
        
    except ImportError:
        print("  librosa not found, trying soundfile...")
        try:
            import soundfile as sf
            
            samples, sample_rate = sf.read(filename, dtype='float64')
            
            if len(samples.shape) == 2:
                channels = samples.shape[1]
            else:
                channels = 1
                
            duration = len(samples) / sample_rate
            
            print(f"  [OK] Loaded successfully with soundfile")
            return samples, sample_rate, duration, channels
            
        except Exception as e:
            print(f"  soundfile failed: {e}")
            print("  Trying pydub (this may be slow)...")
            try:
                from pydub import AudioSegment
                
                audio = AudioSegment.from_mp3(filename)
                duration = len(audio) / 1000.0
                sample_rate = audio.frame_rate
                channels = audio.channels
                
                samples = np.array(audio.get_array_of_samples())
                
                if channels == 2:
                    samples = samples.reshape((-1, 2))
                
                samples = samples.astype(np.float64) / (2**15)
                
                print(f"  [OK] Loaded with pydub")
                return samples, sample_rate, duration, channels
                
            except Exception as e:
                print(f"  Error loading audio: {e}")
                return None, None, None, None

def calculate_peak_levels(samples):
    """Calculate peak levels in dB"""
    if len(samples.shape) == 2:  # Stereo
        peak = np.max(np.abs(samples))
    else:  # Mono
        peak = np.max(np.abs(samples))
    
    peak_db = 20 * np.log10(peak) if peak > 0 else -np.inf
    return peak_db, peak

def calculate_rms_levels(samples):
    """Calculate RMS (Root Mean Square) levels"""
    if len(samples.shape) == 2:  # Stereo
        rms = np.sqrt(np.mean(samples**2))
    else:  # Mono
        rms = np.sqrt(np.mean(samples**2))
    
    rms_db = 20 * np.log10(rms) if rms > 0 else -np.inf
    return rms_db, rms

def calculate_lufs(samples, sample_rate):
    """Estimate integrated LUFS"""
    try:
        import pyloudnorm as pyln
        meter = pyln.Meter(sample_rate)
        
        if len(samples.shape) == 1:
            samples = samples.reshape(-1, 1)
            
        loudness = meter.integrated_loudness(samples)
        return loudness
    except:
        # Fallback: approximate using RMS
        rms_db, _ = calculate_rms_levels(samples)
        return rms_db - 3

def detect_clipping(samples, threshold=0.99):
    """Detect clipping in audio"""
    clipped_samples = np.sum(np.abs(samples) >= threshold)
    total_samples = samples.size
    clipping_percentage = (clipped_samples / total_samples) * 100
    
    return clipped_samples, clipping_percentage

def calculate_dynamic_range(samples, sample_rate):
    """Calculate dynamic range"""
    peak_db, _ = calculate_peak_levels(samples)
    
    # Calculate noise floor (use bottom 10% of signal)
    if len(samples.shape) == 2:
        abs_samples = np.max(np.abs(samples), axis=1)
    else:
        abs_samples = np.abs(samples)
    
    sorted_samples = np.sort(abs_samples)
    noise_floor_idx = int(len(sorted_samples) * 0.1)
    noise_floor = np.mean(sorted_samples[:noise_floor_idx])
    noise_floor_db = 20 * np.log10(noise_floor) if noise_floor > 0 else -np.inf
    
    dynamic_range = peak_db - noise_floor_db
    return dynamic_range, noise_floor_db

def calculate_crest_factor(samples):
    """Calculate crest factor (peak to RMS ratio)"""
    _, peak = calculate_peak_levels(samples)
    _, rms = calculate_rms_levels(samples)
    
    if rms > 0:
        crest_factor = peak / rms
        crest_factor_db = 20 * np.log10(crest_factor)
    else:
        crest_factor_db = np.inf
    
    return crest_factor_db

def analyze_frequency_spectrum(samples, sample_rate):
    """Analyze frequency spectrum"""
    # Use mono signal for spectrum analysis
    if len(samples.shape) == 2:
        mono_samples = np.mean(samples, axis=1)
    else:
        mono_samples = samples
    
    # Use only a portion if file is very long (for speed)
    if len(mono_samples) > sample_rate * 30:  # More than 30 seconds
        print("  Using first 30 seconds for spectrum analysis...")
        mono_samples = mono_samples[:sample_rate * 30]
    
    # Calculate FFT
    fft = np.fft.rfft(mono_samples)
    freqs = np.fft.rfftfreq(len(mono_samples), 1/sample_rate)
    magnitude = np.abs(fft)
    magnitude_db = 20 * np.log10(magnitude + 1e-10)
    
    return freqs, magnitude_db

def plot_waveform(samples, sample_rate, duration):
    """Plot audio waveform"""
    # Downsample for plotting if needed
    plot_samples = samples
    if len(samples) > 100000:
        step = len(samples) // 100000
        plot_samples = samples[::step]
        time = np.linspace(0, duration, len(plot_samples))
    else:
        time = np.linspace(0, duration, len(samples))
    
    plt.figure(figsize=(14, 6))
    
    if len(samples.shape) == 2:
        plt.subplot(2, 1, 1)
        plt.plot(time, plot_samples[:, 0], linewidth=0.5, alpha=0.7)
        plt.title('Left Channel Waveform')
        plt.ylabel('Amplitude')
        plt.ylim(-1, 1)
        plt.grid(True, alpha=0.3)
        
        plt.subplot(2, 1, 2)
        plt.plot(time, plot_samples[:, 1], linewidth=0.5, alpha=0.7)
        plt.title('Right Channel Waveform')
        plt.ylabel('Amplitude')
        plt.xlabel('Time (seconds)')
        plt.ylim(-1, 1)
        plt.grid(True, alpha=0.3)
    else:
        plt.plot(time, plot_samples, linewidth=0.5, alpha=0.7)
        plt.title('Waveform')
        plt.ylabel('Amplitude')
        plt.xlabel('Time (seconds)')
        plt.ylim(-1, 1)
        plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('waveform.png', dpi=100, bbox_inches='tight')
    print("  Saved: waveform.png")
    plt.close()

def plot_spectrum(freqs, magnitude_db):
    """Plot frequency spectrum"""
    plt.figure(figsize=(14, 6))
    
    # Full spectrum
    plt.subplot(1, 2, 1)
    plt.semilogx(freqs[1:], magnitude_db[1:])
    plt.title('Frequency Spectrum (Full)')
    plt.xlabel('Frequency (Hz)')
    plt.ylabel('Magnitude (dB)')
    plt.grid(True, alpha=0.3)
    plt.xlim(20, freqs[-1])
    
    # Focus on audible range
    plt.subplot(1, 2, 2)
    mask = (freqs >= 20) & (freqs <= 20000)
    plt.semilogx(freqs[mask], magnitude_db[mask])
    plt.title('Frequency Spectrum (20Hz - 20kHz)')
    plt.xlabel('Frequency (Hz)')
    plt.ylabel('Magnitude (dB)')
    plt.grid(True, alpha=0.3)
    plt.xlim(20, 20000)
    
    plt.tight_layout()
    plt.savefig('spectrum.png', dpi=100, bbox_inches='tight')
    print("  Saved: spectrum.png")
    plt.close()

def plot_loudness_over_time(samples, sample_rate, window_size=1.0):
    """Plot loudness over time"""
    window_samples = int(window_size * sample_rate)
    
    if len(samples.shape) == 2:
        mono_samples = np.mean(samples, axis=1)
    else:
        mono_samples = samples
    
    # Calculate RMS for each window
    num_windows = len(mono_samples) // window_samples
    loudness_over_time = []
    time_points = []
    
    for i in range(num_windows):
        start = i * window_samples
        end = start + window_samples
        window = mono_samples[start:end]
        rms = np.sqrt(np.mean(window**2))
        rms_db = 20 * np.log10(rms) if rms > 0 else -100
        loudness_over_time.append(rms_db)
        time_points.append(i * window_size)
    
    plt.figure(figsize=(14, 6))
    plt.plot(time_points, loudness_over_time, linewidth=2)
    plt.axhline(y=-14, color='r', linestyle='--', linewidth=2, label='YouTube Target (-14 LUFS)')
    plt.axhline(y=-20, color='g', linestyle='--', alpha=0.7, label='Good Range Lower Bound')
    plt.axhline(y=-10, color='orange', linestyle='--', alpha=0.7, label='Good Range Upper Bound')
    plt.title(f'Loudness Over Time (RMS, {window_size}s windows)')
    plt.xlabel('Time (seconds)')
    plt.ylabel('Loudness (dB)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('loudness_over_time.png', dpi=100, bbox_inches='tight')
    print("  Saved: loudness_over_time.png")
    plt.close()

def main():
    filename = 'full_audio_fixed.wav'
    
    print("=" * 80)
    print("AUDIO LEVEL ANALYSIS FOR YOUTUBE")
    print("=" * 80)
    print(f"\nAnalyzing: {filename}\n")
    
    # Check file size
    file_size = os.path.getsize(filename) / (1024 * 1024)  # MB
    print(f"File size: {file_size:.2f} MB")
    
    # Load audio
    print("\nLoading audio file...")
    samples, sample_rate, duration, channels = load_audio(filename)
    
    if samples is None:
        print("\n[ERROR] Failed to load audio file!")
        print("\nPlease install one of these libraries:")
        print("  pip install librosa")
        print("  pip install soundfile")
        return
    
    print(f"\nBasic Information:")
    print(f"  Duration: {duration:.2f} seconds ({duration/60:.2f} minutes)")
    print(f"  Sample Rate: {sample_rate} Hz")
    print(f"  Channels: {channels} ({'Stereo' if channels == 2 else 'Mono'})")
    print(f"  Total Samples: {len(samples):,}")
    
    # Peak Levels
    print("\n" + "-" * 80)
    print("PEAK LEVELS")
    print("-" * 80)
    peak_db, peak = calculate_peak_levels(samples)
    print(f"  Peak Level: {peak_db:.2f} dBFS")
    print(f"  Peak Value: {peak:.4f}")
    
    if peak_db > -0.1:
        print("  [WARNING] Peak is very close to 0 dBFS - risk of clipping!")
    elif peak_db > -3:
        print("  [CAUTION] Peak is quite high. Consider reducing by a few dB.")
    elif peak_db < -10:
        print("  [INFO] Peak is quite low. You have headroom for louder audio.")
    else:
        print("  [OK] Peak level is good!")
    
    # RMS Levels
    print("\n" + "-" * 80)
    print("RMS (AVERAGE) LEVELS")
    print("-" * 80)
    rms_db, rms = calculate_rms_levels(samples)
    print(f"  RMS Level: {rms_db:.2f} dBFS")
    print(f"  RMS Value: {rms:.4f}")
    
    # LUFS
    print("\n" + "-" * 80)
    print("LOUDNESS (LUFS)")
    print("-" * 80)
    lufs = calculate_lufs(samples, sample_rate)
    print(f"  Integrated Loudness: {lufs:.2f} LUFS")
    print(f"\n  YouTube Recommendations:")
    print(f"    - YouTube normalizes to: -14 LUFS")
    print(f"    - Your audio: {lufs:.2f} LUFS")
    
    if lufs < -14:
        difference = abs(lufs - (-14))
        print(f"    - Your audio is {difference:.2f} LU quieter than YouTube target")
        print(f"    [INFO] YouTube will increase your audio volume by ~{difference:.1f} dB")
        if difference > 6:
            print(f"    [WARNING] Consider increasing your audio level before upload")
    elif lufs > -14:
        difference = lufs - (-14)
        print(f"    - Your audio is {difference:.2f} LU louder than YouTube target")
        print(f"    [WARNING] YouTube will decrease your audio volume by ~{difference:.1f} dB")
        if difference > 3:
            print(f"    [WARNING] Consider reducing your audio level to avoid normalization")
    else:
        print(f"    [OK] Perfect match with YouTube target!")
    
    # Clipping Detection
    print("\n" + "-" * 80)
    print("CLIPPING DETECTION")
    print("-" * 80)
    clipped_samples, clipping_pct = detect_clipping(samples)
    print(f"  Clipped Samples: {clipped_samples:,} ({clipping_pct:.4f}%)")
    
    if clipping_pct > 0.1:
        print(f"  [CRITICAL] Significant clipping detected! Audio quality is degraded.")
    elif clipping_pct > 0.01:
        print(f"  [WARNING] Some clipping detected. Consider reducing levels.")
    elif clipping_pct > 0:
        print(f"  [WARNING] Minor clipping detected ({clipped_samples} samples)")
    else:
        print(f"  [OK] No clipping detected!")
    
    # Dynamic Range
    print("\n" + "-" * 80)
    print("DYNAMIC RANGE")
    print("-" * 80)
    dynamic_range, noise_floor = calculate_dynamic_range(samples, sample_rate)
    print(f"  Dynamic Range: {dynamic_range:.2f} dB")
    print(f"  Noise Floor: {noise_floor:.2f} dBFS")
    
    if dynamic_range > 40:
        print(f"  [EXCELLENT] Excellent dynamic range!")
    elif dynamic_range > 30:
        print(f"  [OK] Good dynamic range")
    elif dynamic_range > 20:
        print(f"  [INFO] Moderate dynamic range - audio may be somewhat compressed")
    else:
        print(f"  [WARNING] Low dynamic range - audio is heavily compressed")
    
    # Crest Factor
    print("\n" + "-" * 80)
    print("CREST FACTOR")
    print("-" * 80)
    crest_factor = calculate_crest_factor(samples)
    print(f"  Crest Factor: {crest_factor:.2f} dB")
    
    if crest_factor > 15:
        print(f"  [INFO] High crest factor - very dynamic audio")
    elif crest_factor > 10:
        print(f"  [OK] Good crest factor - natural dynamics")
    elif crest_factor > 6:
        print(f"  [INFO] Moderate compression applied")
    else:
        print(f"  [WARNING] Heavy compression - audio may sound 'squashed'")
    
    # Generate visualizations
    print("\n" + "-" * 80)
    print("GENERATING VISUALIZATIONS")
    print("-" * 80)
    
    print("\n1. Plotting waveform...")
    plot_waveform(samples, sample_rate, duration)
    
    print("\n2. Analyzing and plotting frequency spectrum...")
    freqs, magnitude_db = analyze_frequency_spectrum(samples, sample_rate)
    plot_spectrum(freqs, magnitude_db)
    
    print("\n3. Plotting loudness over time...")
    plot_loudness_over_time(samples, sample_rate)
    
    # Overall Assessment
    print("\n" + "=" * 80)
    print("OVERALL ASSESSMENT FOR YOUTUBE")
    print("=" * 80)
    
    issues = []
    warnings = []
    good_points = []
    
    # Check all criteria
    if peak_db > -0.1:
        issues.append("Peak level too high - risk of clipping")
    elif peak_db > -3:
        warnings.append("Peak level quite high - consider reducing by 2-3 dB")
    else:
        good_points.append("Peak level is appropriate")
    
    if clipping_pct > 0.1:
        issues.append("Significant clipping detected")
    elif clipping_pct > 0:
        warnings.append("Minor clipping detected")
    else:
        good_points.append("No clipping detected")
    
    lufs_diff = abs(lufs - (-14))
    if lufs_diff > 6:
        warnings.append(f"Loudness is {lufs_diff:.1f} LU away from YouTube target")
    elif lufs_diff > 3:
        warnings.append(f"Loudness is {lufs_diff:.1f} LU away from YouTube target")
    else:
        good_points.append("Loudness is close to YouTube target")
    
    if dynamic_range < 20:
        warnings.append("Low dynamic range - audio is heavily compressed")
    elif dynamic_range > 30:
        good_points.append("Good dynamic range")
    
    # Print assessment
    if issues:
        print("\n[CRITICAL ISSUES]:")
        for issue in issues:
            print(f"  - {issue}")
    
    if warnings:
        print("\n[WARNINGS]:")
        for warning in warnings:
            print(f"  - {warning}")
    
    if good_points:
        print("\n[GOOD POINTS]:")
        for point in good_points:
            print(f"  - {point}")
    
    # Final recommendation
    print("\n" + "=" * 80)
    print("FINAL RECOMMENDATION")
    print("=" * 80)
    
    if issues:
        print("\n[NOT RECOMMENDED] for upload without fixing issues")
        print("\nSuggested actions:")
        if peak_db > -0.1 or clipping_pct > 0.1:
            print("  1. Reduce overall gain by at least 3 dB")
            print("  2. Check for and remove any clipping")
            print("  3. Re-export the audio")
    elif warnings:
        print("\n[CAN BE UPLOADED] but improvements recommended")
        print("\nSuggested improvements:")
        if lufs < -14:
            print(f"  - Increase overall level by ~{abs(lufs - (-14)):.1f} dB for optimal loudness")
        elif lufs > -14:
            print(f"  - Decrease overall level by ~{lufs - (-14):.1f} dB to avoid YouTube normalization")
        if dynamic_range < 25:
            print(f"  - Consider using less compression to preserve dynamics")
    else:
        print("\n[EXCELLENT] Audio is ready for YouTube upload!")
        print("\nYour audio meets all recommended criteria for YouTube.")
    
    print("\n" + "=" * 80)
    print("Analysis complete! Check the generated PNG files for visualizations.")
    print("=" * 80)

if __name__ == "__main__":
    main()
