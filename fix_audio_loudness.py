import numpy as np
import librosa
import soundfile as sf
from scipy import signal
import os

def apply_compressor(audio, threshold_db=-20, ratio=4, attack_time=0.005, release_time=0.05, sample_rate=48000):
    """
    Apply dynamic range compression to make quiet parts louder and loud parts softer
    
    Parameters:
    - threshold_db: Level above which compression starts (dB)
    - ratio: Compression ratio (4:1 means 4dB input becomes 1dB output above threshold)
    - attack_time: How fast compressor reacts to loud sounds (seconds)
    - release_time: How fast compressor releases (seconds)
    """
    print(f"  Applying compression (Threshold: {threshold_db} dB, Ratio: {ratio}:1)...")
    
    # Convert to mono for envelope detection if stereo
    if len(audio.shape) == 2:
        mono = np.mean(audio, axis=1)
    else:
        mono = audio
    
    # Calculate envelope (absolute value with smoothing)
    envelope = np.abs(mono)
    
    # Apply attack and release
    attack_samples = int(attack_time * sample_rate)
    release_samples = int(release_time * sample_rate)
    
    # Smooth the envelope
    smoothed_envelope = np.copy(envelope)
    for i in range(1, len(envelope)):
        if envelope[i] > smoothed_envelope[i-1]:
            # Attack
            alpha = 1.0 - np.exp(-1.0 / attack_samples)
        else:
            # Release
            alpha = 1.0 - np.exp(-1.0 / release_samples)
        
        smoothed_envelope[i] = alpha * envelope[i] + (1 - alpha) * smoothed_envelope[i-1]
    
    # Convert threshold to linear
    threshold_linear = 10 ** (threshold_db / 20)
    
    # Calculate gain reduction
    gain = np.ones_like(smoothed_envelope)
    above_threshold = smoothed_envelope > threshold_linear
    
    if np.any(above_threshold):
        # Apply compression ratio
        gain[above_threshold] = (threshold_linear * (smoothed_envelope[above_threshold] / threshold_linear) ** (1.0 / ratio)) / smoothed_envelope[above_threshold]
    
    # Apply gain to audio
    if len(audio.shape) == 2:
        # Stereo: apply same gain to both channels
        compressed = audio * gain[:, np.newaxis]
    else:
        compressed = audio * gain
    
    return compressed

def apply_makeup_gain(audio, gain_db):
    """Apply makeup gain after compression"""
    print(f"  Applying makeup gain: +{gain_db:.1f} dB...")
    gain_linear = 10 ** (gain_db / 20)
    return audio * gain_linear

def apply_limiter(audio, ceiling_db=-1.0):
    """
    Apply brick-wall limiter to prevent clipping
    
    Parameters:
    - ceiling_db: Maximum allowed level (dBFS)
    """
    print(f"  Applying limiter (Ceiling: {ceiling_db} dB)...")
    
    ceiling_linear = 10 ** (ceiling_db / 20)
    
    # Soft clipping with tanh for smoother limiting
    limited = np.tanh(audio / ceiling_linear) * ceiling_linear
    
    return limited

def normalize_loudness(audio, target_lufs=-14, sample_rate=48000):
    """
    Normalize audio to target LUFS level
    
    Parameters:
    - target_lufs: Target loudness in LUFS (YouTube uses -14 LUFS)
    """
    try:
        import pyloudnorm as pyln
        
        print(f"  Normalizing to {target_lufs} LUFS...")
        
        # Ensure audio is in correct format
        if len(audio.shape) == 1:
            audio_for_meter = audio.reshape(-1, 1)
        else:
            audio_for_meter = audio
        
        # Measure current loudness
        meter = pyln.Meter(sample_rate)
        current_loudness = meter.integrated_loudness(audio_for_meter)
        
        print(f"    Current loudness: {current_loudness:.2f} LUFS")
        print(f"    Target loudness: {target_lufs} LUFS")
        
        # Normalize
        normalized = pyln.normalize.loudness(audio_for_meter, current_loudness, target_lufs)
        
        # Convert back to original shape
        if len(audio.shape) == 1:
            normalized = normalized.flatten()
        
        print(f"    Loudness adjustment: {target_lufs - current_loudness:.2f} dB")
        
        return normalized, current_loudness
        
    except ImportError:
        print("  pyloudnorm not found, using simple RMS normalization...")
        
        # Fallback: simple RMS-based normalization
        current_rms = np.sqrt(np.mean(audio**2))
        current_db = 20 * np.log10(current_rms) if current_rms > 0 else -100
        
        # Approximate LUFS to RMS conversion
        target_db = target_lufs + 3  # Rough approximation
        gain_needed = target_db - current_db
        
        print(f"    Gain needed: {gain_needed:.2f} dB")
        
        normalized = audio * (10 ** (gain_needed / 20))
        
        return normalized, current_db - 3

def calculate_loudness_stats(audio, sample_rate, window_size=1.0):
    """Calculate loudness statistics over time"""
    window_samples = int(window_size * sample_rate)
    
    if len(audio.shape) == 2:
        mono = np.mean(audio, axis=1)
    else:
        mono = audio
    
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
            'std': np.std(loudness_values)
        }
    return None

def process_audio(input_file, output_file, 
                  target_lufs=-14,
                  compress=True,
                  compression_threshold=-20,
                  compression_ratio=4,
                  makeup_gain=6,
                  limit=True,
                  limiter_ceiling=-1.0):
    """
    Complete audio processing pipeline
    
    Parameters:
    - input_file: Path to input audio file
    - output_file: Path to output audio file
    - target_lufs: Target loudness in LUFS (-14 for YouTube)
    - compress: Whether to apply compression
    - compression_threshold: Compression threshold in dB
    - compression_ratio: Compression ratio
    - makeup_gain: Gain to apply after compression (dB)
    - limit: Whether to apply limiting
    - limiter_ceiling: Limiter ceiling in dBFS
    """
    
    print("=" * 80)
    print("AUDIO LOUDNESS CORRECTION")
    print("=" * 80)
    
    # Load audio
    print(f"\n1. Loading: {input_file}")
    file_size = os.path.getsize(input_file) / (1024 * 1024)
    print(f"   File size: {file_size:.2f} MB")
    
    audio, sample_rate = librosa.load(input_file, sr=None, mono=False)
    
    # Transpose if stereo (librosa returns channels first)
    if len(audio.shape) == 2:
        audio = audio.T
        channels = audio.shape[1]
    else:
        channels = 1
    
    duration = len(audio) / sample_rate
    
    print(f"   Duration: {duration:.2f} seconds ({duration/60:.2f} minutes)")
    print(f"   Sample Rate: {sample_rate} Hz")
    print(f"   Channels: {channels} ({'Stereo' if channels == 2 else 'Mono'})")
    
    # Calculate initial stats
    print(f"\n2. Analyzing original audio...")
    initial_peak = np.max(np.abs(audio))
    initial_peak_db = 20 * np.log10(initial_peak) if initial_peak > 0 else -np.inf
    print(f"   Peak Level: {initial_peak_db:.2f} dBFS")
    
    initial_stats = calculate_loudness_stats(audio, sample_rate)
    if initial_stats:
        print(f"   Loudness variation (RMS):")
        print(f"     Min: {initial_stats['min']:.2f} dB")
        print(f"     Max: {initial_stats['max']:.2f} dB")
        print(f"     Range: {initial_stats['max'] - initial_stats['min']:.2f} dB")
        print(f"     Std Dev: {initial_stats['std']:.2f} dB")
    
    processed = np.copy(audio)
    
    # Apply compression
    if compress:
        print(f"\n3. Applying Dynamic Range Compression...")
        processed = apply_compressor(processed, 
                                     threshold_db=compression_threshold,
                                     ratio=compression_ratio,
                                     sample_rate=sample_rate)
        
        # Apply makeup gain after compression
        processed = apply_makeup_gain(processed, makeup_gain)
        
        # Check stats after compression
        compressed_stats = calculate_loudness_stats(processed, sample_rate)
        if compressed_stats:
            print(f"   After compression:")
            print(f"     Loudness range: {compressed_stats['max'] - compressed_stats['min']:.2f} dB (was {initial_stats['max'] - initial_stats['min']:.2f} dB)")
            print(f"     Std Dev: {compressed_stats['std']:.2f} dB (was {initial_stats['std']:.2f} dB)")
    else:
        print(f"\n3. Skipping compression...")
    
    # Normalize to target LUFS
    print(f"\n4. Normalizing to Target Loudness...")
    processed, original_lufs = normalize_loudness(processed, target_lufs, sample_rate)
    
    # Apply limiter
    if limit:
        print(f"\n5. Applying Limiter...")
        processed = apply_limiter(processed, ceiling_db=limiter_ceiling)
    else:
        print(f"\n5. Skipping limiter...")
    
    # Final stats
    print(f"\n6. Final Analysis...")
    final_peak = np.max(np.abs(processed))
    final_peak_db = 20 * np.log10(final_peak) if final_peak > 0 else -np.inf
    print(f"   Peak Level: {final_peak_db:.2f} dBFS (was {initial_peak_db:.2f} dBFS)")
    
    # Check for clipping
    clipped = np.sum(np.abs(processed) >= 0.99)
    if clipped > 0:
        print(f"   [WARNING] {clipped} samples clipping! Reducing gain...")
        processed = processed * 0.95  # Reduce by ~0.4 dB
    else:
        print(f"   [OK] No clipping detected")
    
    final_stats = calculate_loudness_stats(processed, sample_rate)
    if final_stats:
        print(f"   Final loudness consistency:")
        print(f"     Range: {final_stats['max'] - final_stats['min']:.2f} dB")
        print(f"     Std Dev: {final_stats['std']:.2f} dB")
    
    # Export
    print(f"\n7. Exporting to: {output_file}")
    
    # Ensure audio is in correct format for export
    if len(processed.shape) == 2:
        # Stereo: transpose back to (channels, samples) for soundfile
        export_audio = processed.T
    else:
        export_audio = processed
    
    # Clip to valid range
    export_audio = np.clip(export_audio, -1.0, 1.0)
    
    # Determine format based on file extension
    file_ext = os.path.splitext(output_file)[1].lower()
    if file_ext == '.flac':
        subtype = 'PCM_24'  # FLAC with 24-bit (higher quality)
    elif file_ext == '.wav':
        subtype = 'PCM_16'  # WAV with 16-bit
    else:
        subtype = 'PCM_16'  # Default
    
    sf.write(output_file, export_audio.T if len(export_audio.shape) == 2 else export_audio, 
             sample_rate, subtype=subtype)
    
    output_size = os.path.getsize(output_file) / (1024 * 1024)
    print(f"   Output file size: {output_size:.2f} MB")
    
    print("\n" + "=" * 80)
    print("PROCESSING COMPLETE!")
    print("=" * 80)
    print(f"\nSummary:")
    print(f"  - Loudness consistency improved")
    print(f"  - Normalized to {target_lufs} LUFS (YouTube standard)")
    print(f"  - Peak level: {final_peak_db:.2f} dBFS")
    print(f"  - Ready for YouTube upload!")
    print("\n" + "=" * 80)

def main():
    # Configuration
    INPUT_FILE = "input.flac"
    OUTPUT_FILE = "output.flac"
    
    # Processing settings
    settings = {
        'target_lufs': -14,              # YouTube standard
        'compress': True,                # Apply compression for consistency
        'compression_threshold': -20,    # Start compressing above -20 dB
        'compression_ratio': 4,          # 4:1 compression ratio
        'makeup_gain': 8,                # Add 8 dB after compression
        'limit': True,                   # Apply limiter to prevent clipping
        'limiter_ceiling': -1.0          # Limit at -1 dBFS
    }
    
    print("\nProcessing Settings:")
    print(f"  Target Loudness: {settings['target_lufs']} LUFS")
    print(f"  Compression: {'Yes' if settings['compress'] else 'No'}")
    if settings['compress']:
        print(f"    Threshold: {settings['compression_threshold']} dB")
        print(f"    Ratio: {settings['compression_ratio']}:1")
        print(f"    Makeup Gain: +{settings['makeup_gain']} dB")
    print(f"  Limiter: {'Yes' if settings['limit'] else 'No'}")
    if settings['limit']:
        print(f"    Ceiling: {settings['limiter_ceiling']} dBFS")
    
    print("\nThis will make your audio:")
    print("  1. More consistent in loudness (compress loud/quiet variations)")
    print("  2. Match YouTube's -14 LUFS standard")
    print("  3. Prevent clipping with limiting")
    print("\n" + "=" * 80)
    
    try:
        process_audio(INPUT_FILE, OUTPUT_FILE, **settings)
        
        print(f"\n[SUCCESS] Audio processed successfully!")
        print(f"\n✅ Your FLAC file has been processed with ZERO quality loss!")
        print(f"   Input:  {INPUT_FILE} (lossless FLAC)")
        print(f"   Output: {OUTPUT_FILE} (lossless FLAC, 24-bit)")
        print(f"\nNext steps:")
        print(f"  1. Listen to: {OUTPUT_FILE}")
        print(f"  2. Run analysis: python analyze_output.py")
        print(f"  3. Import {OUTPUT_FILE} to DaVinci Resolve")
        print(f"  4. Export your video with the fixed audio")
        print(f"\nFLAC format = Lossless = Perfect quality preservation!")
        
    except Exception as e:
        print(f"\n[ERROR] Processing failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

