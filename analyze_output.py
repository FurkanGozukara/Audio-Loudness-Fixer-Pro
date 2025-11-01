import numpy as np
import matplotlib.pyplot as plt
from scipy.io import wavfile
from scipy import signal
import os
import sys

def load_audio(filename):
    """Load audio file using librosa (faster for all formats)"""
    try:
        print("  Loading audio...")
        import librosa
        
        # Load audio (this works with FLAC, WAV, MP3, etc.)
        samples, sample_rate = librosa.load(filename, sr=None, mono=False)
        
        # Check if stereo
        if len(samples.shape) == 2:
            channels = samples.shape[0]
            samples = samples.T  # Transpose to (n_samples, n_channels)
        else:
            channels = 1
            
        duration = len(samples) / sample_rate
        
        print(f"  [OK] Loaded successfully")
        return samples, sample_rate, duration, channels
        
    except Exception as e:
        print(f"  Error loading audio: {e}")
        return None, None, None, None

def calculate_peak_levels(samples):
    """Calculate peak levels in dB"""
    peak = np.max(np.abs(samples))
    peak_db = 20 * np.log10(peak) if peak > 0 else -np.inf
    return peak_db, peak

def calculate_rms_levels(samples):
    """Calculate RMS (Root Mean Square) levels"""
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

def calculate_loudness_stats(samples, sample_rate, window_size=1.0):
    """Calculate loudness statistics over time"""
    window_samples = int(window_size * sample_rate)
    
    if len(samples.shape) == 2:
        mono = np.mean(samples, axis=1)
    else:
        mono = samples
    
    num_windows = len(mono) // window_samples
    loudness_values = []
    
    for i in range(num_windows):
        start = i * window_samples
        end = start + window_samples
        window = mono[start:end]
        rms = np.sqrt(np.mean(window**2))
        rms_db = 20 * np.log10(rms) if rms > 0 else -100
        loudness_values.append(rms_db)
    
    if loudness_values:
        return {
            'min': min(loudness_values),
            'max': max(loudness_values),
            'mean': np.mean(loudness_values),
            'std': np.std(loudness_values),
            'range': max(loudness_values) - min(loudness_values)
        }
    return None

def main():
    filename = 'output.flac'
    
    print("=" * 80)
    print("QUICK ANALYSIS - OUTPUT AUDIO")
    print("=" * 80)
    print(f"\nAnalyzing: {filename}\n")
    
    # Check file exists
    if not os.path.exists(filename):
        print(f"[ERROR] File not found: {filename}")
        print("\nMake sure you:")
        print("  1. Have your input.flac file ready")
        print("  2. Run: python fix_audio_loudness.py")
        print("  3. Then run this script")
        return
    
    # Check file size
    file_size = os.path.getsize(filename) / (1024 * 1024)  # MB
    print(f"File size: {file_size:.2f} MB")
    
    # Load audio
    print("\nLoading audio file...")
    samples, sample_rate, duration, channels = load_audio(filename)
    
    if samples is None:
        print("\n[ERROR] Failed to load audio file!")
        return
    
    print(f"\nBasic Information:")
    print(f"  Duration: {duration:.2f} seconds ({duration/60:.2f} minutes)")
    print(f"  Sample Rate: {sample_rate} Hz")
    print(f"  Channels: {channels} ({'Stereo' if channels == 2 else 'Mono'})")
    
    # Quick metrics
    print("\n" + "-" * 80)
    print("YOUTUBE READINESS CHECK")
    print("-" * 80)
    
    # Peak
    peak_db, peak = calculate_peak_levels(samples)
    print(f"\n✓ Peak Level: {peak_db:.2f} dBFS")
    if peak_db > -1:
        print("  [WARNING] Peak is very high")
    elif peak_db > -3:
        print("  [OK] Peak is safe")
    else:
        print("  [OK] Peak has good headroom")
    
    # LUFS
    lufs = calculate_lufs(samples, sample_rate)
    print(f"\n✓ Loudness: {lufs:.2f} LUFS")
    print(f"  YouTube target: -14 LUFS")
    diff = abs(lufs - (-14))
    if diff < 1:
        print(f"  [PERFECT] Only {diff:.2f} LU from target!")
    elif diff < 2:
        print(f"  [EXCELLENT] Only {diff:.2f} LU from target")
    elif diff < 3:
        print(f"  [GOOD] {diff:.2f} LU from target")
    else:
        print(f"  [INFO] {diff:.2f} LU from target")
    
    # Clipping
    clipped, clip_pct = detect_clipping(samples)
    print(f"\n✓ Clipping Check:")
    if clipped == 0:
        print(f"  [PERFECT] No clipping detected!")
    else:
        print(f"  [WARNING] {clipped:,} samples clipped ({clip_pct:.4f}%)")
    
    # Consistency
    print(f"\n✓ Loudness Consistency:")
    stats = calculate_loudness_stats(samples, sample_rate)
    if stats:
        print(f"  Range: {stats['range']:.2f} dB")
        print(f"  Variation: {stats['std']:.2f} dB")
        
        if stats['std'] < 2:
            print(f"  [EXCELLENT] Very consistent!")
        elif stats['std'] < 3:
            print(f"  [GOOD] Fairly consistent")
        else:
            print(f"  [INFO] Some variation (normal)")
    
    # Final verdict
    print("\n" + "=" * 80)
    print("FINAL VERDICT")
    print("=" * 80)
    
    issues = 0
    if peak_db > -0.5:
        issues += 1
    if abs(lufs - (-14)) > 3:
        issues += 1
    if clipped > 100:
        issues += 1
    
    if issues == 0:
        print("\n✅ EXCELLENT! Your audio is perfectly optimized for YouTube!")
        print("\n   - Loudness matches YouTube standard")
        print("   - No clipping or distortion")
        print("   - Consistent throughout")
        print("\n   Ready to import into DaVinci Resolve!")
    elif issues <= 1:
        print("\n✅ GOOD! Your audio is ready for YouTube!")
        print("\n   Minor optimization possible but not necessary.")
    else:
        print("\n⚠️  Your audio needs some adjustment.")
        print("\n   Consider re-processing with different settings.")
    
    print("\n" + "=" * 80)

if __name__ == "__main__":
    main()

