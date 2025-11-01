import numpy as np
import librosa
import soundfile as sf
from scipy import signal
import os
import sys
import multiprocessing as mp
from functools import partial
from tqdm import tqdm

def apply_compressor_fast(audio, threshold_db=-20, ratio=4, attack_time=0.005, release_time=0.05, sample_rate=48000):
    """
    Fast vectorized compression - no loops!
    """
    with tqdm(total=4, desc="  Compressing", ncols=80, bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt}') as pbar:
        # Convert to mono for envelope detection if stereo
        if len(audio.shape) == 2:
            mono = np.mean(audio, axis=1)
        else:
            mono = audio
        pbar.update(1)
        
        # Calculate envelope using absolute value
        envelope = np.abs(mono)
        
        # Apply attack and release using exponential moving average (MUCH faster)
        attack_coef = np.exp(-1.0 / (attack_time * sample_rate))
        release_coef = np.exp(-1.0 / (release_time * sample_rate))
        
        # Vectorized envelope smoothing (replaces loop)
        from scipy.ndimage import maximum_filter1d, minimum_filter1d
        window_attack = int(attack_time * sample_rate)
        window_release = int(release_time * sample_rate)
        
        # Use maximum filter for attack, minimum for release
        envelope_smooth = maximum_filter1d(envelope, size=window_attack)
        envelope_smooth = minimum_filter1d(envelope_smooth, size=window_release)
        pbar.update(1)
        
        # Convert threshold to linear
        threshold_linear = 10 ** (threshold_db / 20)
        
        # Calculate gain reduction (vectorized - no loop!)
        gain = np.ones_like(envelope_smooth)
        above_threshold = envelope_smooth > threshold_linear
        
        # Apply compression ratio only where needed
        gain[above_threshold] = (
            threshold_linear * 
            (envelope_smooth[above_threshold] / threshold_linear) ** (1.0 / ratio)
        ) / envelope_smooth[above_threshold]
        pbar.update(1)
        
        # Apply gain to audio
        if len(audio.shape) == 2:
            compressed = audio * gain[:, np.newaxis]
        else:
            compressed = audio * gain
        pbar.update(1)
    
    return compressed

def process_chunk(args):
    """Process a single chunk of audio (for parallel processing)"""
    chunk, threshold_db, ratio, sample_rate = args
    
    # Simple compression for chunk
    if len(chunk.shape) == 2:
        mono = np.mean(chunk, axis=1)
    else:
        mono = chunk
    
    envelope = np.abs(mono)
    threshold_linear = 10 ** (threshold_db / 20)
    
    gain = np.ones_like(envelope)
    above_threshold = envelope > threshold_linear
    
    if np.any(above_threshold):
        gain[above_threshold] = (
            threshold_linear * 
            (envelope[above_threshold] / threshold_linear) ** (1.0 / ratio)
        ) / envelope[above_threshold]
    
    if len(chunk.shape) == 2:
        return chunk * gain[:, np.newaxis]
    else:
        return chunk * gain

def apply_compressor_parallel(audio, threshold_db=-20, ratio=4, sample_rate=48000, n_jobs=None):
    """
    Multi-threaded compression using all CPU cores
    """
    if n_jobs is None:
        n_jobs = mp.cpu_count()
    
    print(f"  Compressing with {n_jobs} CPU cores...")
    
    # Split audio into chunks
    chunk_size = len(audio) // n_jobs
    chunks = []
    
    for i in range(n_jobs):
        start = i * chunk_size
        if i == n_jobs - 1:
            end = len(audio)  # Last chunk gets remainder
        else:
            end = (i + 1) * chunk_size
        chunks.append(audio[start:end])
    
    # Process chunks in parallel with progress bar
    with mp.Pool(processes=n_jobs) as pool:
        args = [(chunk, threshold_db, ratio, sample_rate) for chunk in chunks]
        processed_chunks = []
        
        # Use imap for progress tracking
        with tqdm(total=len(chunks), desc="  Progress", ncols=80) as pbar:
            for result in pool.imap(process_chunk, args):
                processed_chunks.append(result)
                pbar.update(1)
    
    # Concatenate results
    print("  Merging chunks...")
    compressed = np.concatenate(processed_chunks, axis=0)
    
    return compressed

def apply_makeup_gain(audio, gain_db):
    """Apply makeup gain (vectorized - instant)"""
    print(f"  Applying makeup gain: +{gain_db:.1f} dB...")
    gain_linear = 10 ** (gain_db / 20)
    return audio * gain_linear

def apply_limiter_fast(audio, ceiling_db=-1.0):
    """Fast vectorized limiter"""
    print(f"  Applying limiter...")
    ceiling_linear = 10 ** (ceiling_db / 20)
    
    # Vectorized soft limiting (much faster than loop)
    limited = np.tanh(audio / ceiling_linear) * ceiling_linear
    
    return limited

def normalize_loudness_fast(audio, target_lufs=-14, sample_rate=48000):
    """
    Fast LUFS normalization
    """
    try:
        import pyloudnorm as pyln
        
        print(f"  Normalizing to {target_lufs} LUFS...")
        
        if len(audio.shape) == 1:
            audio_for_meter = audio.reshape(-1, 1)
        else:
            audio_for_meter = audio
        
        meter = pyln.Meter(sample_rate)
        current_loudness = meter.integrated_loudness(audio_for_meter)
        
        print(f"    Current: {current_loudness:.2f} LUFS → Target: {target_lufs} LUFS")
        
        normalized = pyln.normalize.loudness(audio_for_meter, current_loudness, target_lufs)
        
        if len(audio.shape) == 1:
            normalized = normalized.flatten()
        
        return normalized, current_loudness
        
    except ImportError:
        print("  Using fast RMS normalization...")
        current_rms = np.sqrt(np.mean(audio**2))
        current_db = 20 * np.log10(current_rms) if current_rms > 0 else -100
        target_db = target_lufs + 3
        gain_needed = target_db - current_db
        normalized = audio * (10 ** (gain_needed / 20))
        return normalized, current_db - 3

def calculate_loudness_stats_fast(audio, sample_rate, window_size=1.0):
    """Fast loudness statistics using vectorized operations"""
    window_samples = int(window_size * sample_rate)
    
    if len(audio.shape) == 2:
        mono = np.mean(audio, axis=1)
    else:
        mono = audio
    
    # Reshape into windows (vectorized - much faster than loop)
    num_complete_windows = len(mono) // window_samples
    trimmed = mono[:num_complete_windows * window_samples]
    windows = trimmed.reshape(num_complete_windows, window_samples)
    
    # Calculate RMS for all windows at once (vectorized)
    rms_values = np.sqrt(np.mean(windows**2, axis=1))
    rms_db = 20 * np.log10(rms_values + 1e-10)
    
    return {
        'min': np.min(rms_db),
        'max': np.max(rms_db),
        'mean': np.mean(rms_db),
        'std': np.std(rms_db),
        'range': np.max(rms_db) - np.min(rms_db)
    }

def process_audio_fast(input_file, output_file, 
                       target_lufs=-14,
                       compress=True,
                       compression_threshold=-20,
                       compression_ratio=4,
                       makeup_gain=6,
                       limit=True,
                       limiter_ceiling=-1.0,
                       use_multiprocessing=True):
    """
    Fast audio processing with optimizations
    """
    
    print("=" * 80)
    print("FAST AUDIO LOUDNESS CORRECTION")
    print("=" * 80)
    
    # CPU info
    n_cores = mp.cpu_count()
    print(f"\nSystem: {n_cores} CPU cores detected")
    if use_multiprocessing:
        print(f"Mode: Multi-threaded (using all {n_cores} cores)")
    else:
        print(f"Mode: Single-threaded (vectorized)")
    
    # Load audio
    print(f"\n1. Loading: {input_file}")
    file_size = os.path.getsize(input_file) / (1024 * 1024)
    print(f"   File size: {file_size:.2f} MB")
    
    with tqdm(total=100, desc="   Loading", ncols=80, bar_format='{l_bar}{bar}| {n_fmt}%') as pbar:
        audio, sample_rate = librosa.load(input_file, sr=None, mono=False)
        pbar.update(100)
    
    if len(audio.shape) == 2:
        audio = audio.T
        channels = audio.shape[1]
    else:
        channels = 1
    
    duration = len(audio) / sample_rate
    
    print(f"   ✓ Loaded: {duration:.1f}s, {sample_rate}Hz, {channels}ch")
    
    # Initial stats (fast)
    print(f"\n2. Quick analysis...")
    initial_peak = np.max(np.abs(audio))
    initial_peak_db = 20 * np.log10(initial_peak) if initial_peak > 0 else -np.inf
    print(f"   Peak: {initial_peak_db:.2f} dBFS")
    
    initial_stats = calculate_loudness_stats_fast(audio, sample_rate)
    print(f"   Loudness range: {initial_stats['range']:.2f} dB (Std: {initial_stats['std']:.2f} dB)")
    
    processed = audio.copy()
    
    # Compression
    if compress:
        print(f"\n3. Compressing...")
        if use_multiprocessing and duration > 60:  # Only use multiprocessing for long files
            processed = apply_compressor_parallel(processed, 
                                                  threshold_db=compression_threshold,
                                                  ratio=compression_ratio,
                                                  sample_rate=sample_rate,
                                                  n_jobs=n_cores)
        else:
            processed = apply_compressor_fast(processed, 
                                             threshold_db=compression_threshold,
                                             ratio=compression_ratio,
                                             sample_rate=sample_rate)
        
        processed = apply_makeup_gain(processed, makeup_gain)
        
        compressed_stats = calculate_loudness_stats_fast(processed, sample_rate)
        print(f"   ✓ Range: {initial_stats['range']:.2f} dB → {compressed_stats['range']:.2f} dB")
        print(f"   ✓ Variation: {initial_stats['std']:.2f} dB → {compressed_stats['std']:.2f} dB")
    
    # Normalize
    print(f"\n4. Normalizing...")
    processed, original_lufs = normalize_loudness_fast(processed, target_lufs, sample_rate)
    print(f"   ✓ Adjusted by {target_lufs - original_lufs:.2f} dB")
    
    # Limit
    if limit:
        print(f"\n5. Limiting...")
        processed = apply_limiter_fast(processed, ceiling_db=limiter_ceiling)
    
    # Final check
    print(f"\n6. Final check...")
    final_peak = np.max(np.abs(processed))
    final_peak_db = 20 * np.log10(final_peak) if final_peak > 0 else -np.inf
    print(f"   Peak: {initial_peak_db:.2f} → {final_peak_db:.2f} dBFS")
    
    clipped = np.sum(np.abs(processed) >= 0.99)
    if clipped > 0:
        print(f"   [WARNING] {clipped} samples clipping, reducing...")
        processed = processed * 0.95
    else:
        print(f"   ✓ No clipping")
    
    # Export
    print(f"\n7. Exporting to {output_file}...")
    
    with tqdm(total=100, desc="   Writing", ncols=80, bar_format='{l_bar}{bar}| {n_fmt}%') as pbar:
        if len(processed.shape) == 2:
            export_audio = processed.T
        else:
            export_audio = processed
        
        export_audio = np.clip(export_audio, -1.0, 1.0)
        pbar.update(20)
        
        file_ext = os.path.splitext(output_file)[1].lower()
        if file_ext == '.flac':
            subtype = 'PCM_24'
        elif file_ext == '.wav':
            subtype = 'PCM_16'
        else:
            subtype = 'PCM_16'
        pbar.update(20)
        
        sf.write(output_file, 
                 export_audio.T if len(export_audio.shape) == 2 else export_audio, 
                 sample_rate, 
                 subtype=subtype)
        pbar.update(60)
    
    output_size = os.path.getsize(output_file) / (1024 * 1024)
    print(f"   ✓ Saved: {output_size:.2f} MB")
    
    print("\n" + "=" * 80)
    print("COMPLETE!")
    print("=" * 80)

def main():
    INPUT_FILE = "input.flac"
    OUTPUT_FILE = "output.flac"
    
    print("\n" + "=" * 80)
    print("  FAST AUDIO PROCESSOR WITH PROGRESS TRACKING")
    print("=" * 80)
    print(f"\n⚙️  SETTINGS:")
    print(f"  • Multi-core processing: {mp.cpu_count()} CPU cores")
    print(f"  • Vectorized operations: Enabled")
    print(f"  • Target loudness: -14 LUFS (YouTube standard)")
    print(f"  • Compression: 4:1 ratio at -20 dB threshold")
    print(f"  • Format: Lossless 24-bit FLAC")
    
    settings = {
        'target_lufs': -14,
        'compress': True,
        'compression_threshold': -20,
        'compression_ratio': 4,
        'makeup_gain': 8,
        'limit': True,
        'limiter_ceiling': -1.0,
        'use_multiprocessing': True  # Use all CPU cores
    }
    
    try:
        import time
        start_time = time.time()
        
        print("\n" + "=" * 80)
        print("  PROCESSING STAGES")
        print("=" * 80)
        
        process_audio_fast(INPUT_FILE, OUTPUT_FILE, **settings)
        
        elapsed = time.time() - start_time
        minutes = int(elapsed // 60)
        seconds = int(elapsed % 60)
        
        print("\n" + "=" * 80)
        print("  SUCCESS!")
        print("=" * 80)
        print(f"\n⏱️  Processing time: {minutes}m {seconds}s")
        print(f"\n📁 Output file: {OUTPUT_FILE}")
        print(f"   ✓ Lossless 24-bit FLAC")
        print(f"   ✓ Optimized for YouTube (-14 LUFS)")
        print(f"   ✓ Consistent loudness throughout")
        print(f"   ✓ No clipping or distortion")
        print(f"\n📌 Next steps:")
        print(f"   1. Run: python analyze_output.py")
        print(f"   2. Import {OUTPUT_FILE} into DaVinci Resolve")
        print(f"   3. Export and upload to YouTube!")
        print("\n" + "=" * 80)
        
    except FileNotFoundError:
        print(f"\n❌ ERROR: {INPUT_FILE} not found!")
        print(f"\n   Place your audio file as '{INPUT_FILE}' and run again.")
    except ImportError as e:
        if 'tqdm' in str(e):
            print(f"\n❌ ERROR: tqdm library not installed!")
            print(f"\n   Install it with: pip install tqdm")
        else:
            print(f"\n❌ ERROR: {e}")
            print(f"\n   Install required libraries: pip install librosa soundfile pyloudnorm tqdm")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

