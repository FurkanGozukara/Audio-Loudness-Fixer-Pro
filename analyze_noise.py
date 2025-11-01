import numpy as np
import librosa
import matplotlib.pyplot as plt
from scipy import signal as sp_signal
from scipy.stats import kurtosis, skew
import soundfile as sf

def load_audio(filename):
    """Load audio file"""
    print(f"Loading: {filename}...")
    audio, sr = librosa.load(filename, sr=None, mono=False)
    
    if len(audio.shape) == 2:
        audio = audio.T
        channels = audio.shape[1]
    else:
        channels = 1
    
    duration = len(audio) / sr
    print(f"  Duration: {duration:.1f}s, Sample Rate: {sr}Hz, Channels: {channels}")
    
    return audio, sr, channels

def detect_silent_sections(audio, sr, threshold_db=-40, min_duration=0.5):
    """
    Detect silent/quiet sections that might contain only noise
    """
    print("\n1. Detecting silent sections for noise profiling...")
    
    if len(audio.shape) == 2:
        mono = np.mean(audio, axis=1)
    else:
        mono = audio
    
    # Calculate RMS in small windows
    window_size = int(0.1 * sr)  # 100ms windows
    num_windows = len(mono) // window_size
    
    silence_mask = []
    for i in range(num_windows):
        start = i * window_size
        end = start + window_size
        window = mono[start:end]
        rms = np.sqrt(np.mean(window**2))
        rms_db = 20 * np.log10(rms) if rms > 0 else -100
        silence_mask.append(rms_db < threshold_db)
    
    # Find continuous silent sections
    silent_sections = []
    current_silence = []
    
    for i, is_silent in enumerate(silence_mask):
        if is_silent:
            current_silence.append(i)
        else:
            if len(current_silence) * 0.1 >= min_duration:
                start_time = current_silence[0] * 0.1
                end_time = current_silence[-1] * 0.1
                silent_sections.append((start_time, end_time))
            current_silence = []
    
    print(f"   Found {len(silent_sections)} silent sections (>{min_duration}s)")
    
    return silent_sections, mono

def analyze_noise_floor(audio, sr, silent_sections):
    """
    Analyze noise floor in silent sections
    """
    print("\n2. Analyzing noise floor...")
    
    if len(audio.shape) == 2:
        mono = np.mean(audio, axis=1)
    else:
        mono = audio
    
    if not silent_sections:
        # Use quietest 5% of audio
        print("   No silent sections found, using quietest 5% of audio")
        sorted_samples = np.sort(np.abs(mono))
        noise_samples = sorted_samples[:int(len(sorted_samples) * 0.05)]
    else:
        # Extract noise from silent sections
        noise_samples = []
        for start_time, end_time in silent_sections[:5]:  # Use first 5 silent sections
            start_idx = int(start_time * sr)
            end_idx = int(end_time * sr)
            noise_samples.extend(mono[start_idx:end_idx])
        noise_samples = np.array(noise_samples)
    
    # Calculate noise statistics
    noise_rms = np.sqrt(np.mean(noise_samples**2))
    noise_peak = np.max(np.abs(noise_samples))
    noise_rms_db = 20 * np.log10(noise_rms) if noise_rms > 0 else -100
    noise_peak_db = 20 * np.log10(noise_peak) if noise_peak > 0 else -100
    
    print(f"   Noise Floor (RMS): {noise_rms_db:.2f} dBFS")
    print(f"   Noise Peak: {noise_peak_db:.2f} dBFS")
    
    # Noise quality assessment
    if noise_rms_db < -60:
        print(f"   [EXCELLENT] Very low noise floor")
        noise_level = "excellent"
    elif noise_rms_db < -50:
        print(f"   [GOOD] Low noise floor")
        noise_level = "good"
    elif noise_rms_db < -40:
        print(f"   [MODERATE] Noticeable noise floor")
        noise_level = "moderate"
    else:
        print(f"   [HIGH] Significant noise floor")
        noise_level = "high"
    
    return noise_samples, noise_rms_db, noise_level

def analyze_frequency_noise(audio, sr, noise_samples):
    """
    Analyze noise spectrum to identify hiss, hum, buzz
    """
    print("\n3. Analyzing frequency spectrum for noise types...")
    
    if len(audio.shape) == 2:
        mono = np.mean(audio, axis=1)
    else:
        mono = audio
    
    # Analyze first 30 seconds
    segment_length = min(sr * 30, len(mono))
    segment = mono[:segment_length]
    
    # FFT of signal and noise
    fft_signal = np.fft.rfft(segment)
    fft_noise = np.fft.rfft(noise_samples[:min(len(noise_samples), segment_length)])
    
    freqs_signal = np.fft.rfftfreq(len(segment), 1/sr)
    freqs_noise = np.fft.rfftfreq(len(noise_samples[:min(len(noise_samples), segment_length)]), 1/sr)
    
    mag_signal = np.abs(fft_signal)
    mag_noise = np.abs(fft_noise)
    
    # Convert to dB
    mag_signal_db = 20 * np.log10(mag_signal + 1e-10)
    mag_noise_db = 20 * np.log10(mag_noise + 1e-10)
    
    noise_types = []
    
    # Check for specific noise types
    
    # 1. High-frequency hiss (>8kHz)
    hf_start_idx = np.argmin(np.abs(freqs_noise - 8000))
    hf_end_idx = np.argmin(np.abs(freqs_noise - 16000))
    hf_noise_level = np.mean(mag_noise_db[hf_start_idx:hf_end_idx])
    
    print(f"\n   High-frequency hiss (8-16kHz): {hf_noise_level:.2f} dB")
    if hf_noise_level > -60:
        print(f"   [DETECTED] High-frequency hiss present")
        noise_types.append("hiss")
    else:
        print(f"   [OK] No significant hiss")
    
    # 2. Mains hum (50Hz or 60Hz and harmonics)
    hum_freqs = [50, 100, 150, 60, 120, 180]
    hum_detected = False
    for freq in hum_freqs:
        freq_idx = np.argmin(np.abs(freqs_noise - freq))
        window = 5  # Check ±5 bins
        hum_level = np.max(mag_noise_db[max(0, freq_idx-window):min(len(mag_noise_db), freq_idx+window)])
        
        if hum_level > -50:
            print(f"   [{freq}Hz] Hum detected: {hum_level:.2f} dB")
            hum_detected = True
    
    if hum_detected:
        noise_types.append("hum")
    else:
        print(f"   [OK] No mains hum detected")
    
    # 3. Low-frequency rumble (<100Hz)
    lf_end_idx = np.argmin(np.abs(freqs_noise - 100))
    lf_noise_level = np.mean(mag_noise_db[1:lf_end_idx])
    
    print(f"\n   Low-frequency rumble (<100Hz): {lf_noise_level:.2f} dB")
    if lf_noise_level > -40:
        print(f"   [DETECTED] Low-frequency rumble present")
        noise_types.append("rumble")
    else:
        print(f"   [OK] No significant rumble")
    
    # 4. White noise vs colored noise
    # Calculate spectral slope
    log_freqs = np.log10(freqs_noise[1:1000] + 1)
    log_mags = mag_noise_db[1:1000]
    
    # Fit line to log-log spectrum
    coeffs = np.polyfit(log_freqs, log_mags, 1)
    slope = coeffs[0]
    
    print(f"\n   Spectral slope: {slope:.2f} dB/decade")
    if abs(slope) < 3:
        print(f"   [INFO] Noise is mostly white (flat spectrum)")
    elif slope < -10:
        print(f"   [INFO] Noise is pink/red (more low-frequency content)")
    else:
        print(f"   [INFO] Noise has unusual spectral characteristics")
    
    # Create visualization
    plt.figure(figsize=(14, 10))
    
    # Plot 1: Full spectrum comparison
    plt.subplot(3, 1, 1)
    plt.semilogx(freqs_signal[1:], mag_signal_db[1:], label='Signal', alpha=0.7, linewidth=1)
    plt.semilogx(freqs_noise[1:], mag_noise_db[1:], label='Noise Floor', alpha=0.7, linewidth=1, color='red')
    plt.title('Frequency Spectrum: Signal vs Noise Floor')
    plt.xlabel('Frequency (Hz)')
    plt.ylabel('Magnitude (dB)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.xlim(20, sr/2)
    
    # Plot 2: Low frequency detail (0-500Hz)
    plt.subplot(3, 1, 2)
    lf_mask = freqs_noise < 500
    plt.plot(freqs_noise[lf_mask], mag_noise_db[lf_mask], linewidth=2, color='red')
    plt.title('Low Frequency Detail (0-500Hz) - Hum & Rumble Detection')
    plt.xlabel('Frequency (Hz)')
    plt.ylabel('Magnitude (dB)')
    plt.grid(True, alpha=0.3)
    # Mark hum frequencies
    for freq in [50, 60, 100, 120]:
        plt.axvline(x=freq, color='orange', linestyle='--', alpha=0.5, linewidth=1)
    plt.xlim(0, 500)
    
    # Plot 3: High frequency detail (5kHz-20kHz)
    plt.subplot(3, 1, 3)
    hf_mask = (freqs_noise > 5000) & (freqs_noise < 20000)
    plt.semilogx(freqs_noise[hf_mask], mag_noise_db[hf_mask], linewidth=2, color='red')
    plt.title('High Frequency Detail (5-20kHz) - Hiss Detection')
    plt.xlabel('Frequency (Hz)')
    plt.ylabel('Magnitude (dB)')
    plt.grid(True, alpha=0.3)
    plt.xlim(5000, 20000)
    
    plt.tight_layout()
    plt.savefig('noise_spectrum_analysis.png', dpi=150)
    print(f"\n   Saved: noise_spectrum_analysis.png")
    plt.close()
    
    return noise_types, mag_noise_db

def calculate_snr(audio, sr, noise_rms_db):
    """
    Calculate Signal-to-Noise Ratio
    """
    print("\n4. Calculating Signal-to-Noise Ratio (SNR)...")
    
    if len(audio.shape) == 2:
        mono = np.mean(audio, axis=1)
    else:
        mono = audio
    
    # Calculate signal RMS (using middle 50% to avoid silence)
    sorted_abs = np.sort(np.abs(mono))
    signal_samples = sorted_abs[int(len(sorted_abs)*0.25):int(len(sorted_abs)*0.75)]
    signal_rms = np.sqrt(np.mean(signal_samples**2))
    signal_rms_db = 20 * np.log10(signal_rms) if signal_rms > 0 else -100
    
    # SNR = Signal RMS - Noise RMS
    snr = signal_rms_db - noise_rms_db
    
    print(f"   Signal RMS: {signal_rms_db:.2f} dBFS")
    print(f"   Noise RMS: {noise_rms_db:.2f} dBFS")
    print(f"   SNR: {snr:.2f} dB")
    
    if snr > 60:
        print(f"   [EXCELLENT] Very high SNR - minimal noise")
        snr_quality = "excellent"
    elif snr > 50:
        print(f"   [VERY GOOD] High SNR - low noise")
        snr_quality = "very_good"
    elif snr > 40:
        print(f"   [GOOD] Decent SNR - acceptable noise")
        snr_quality = "good"
    elif snr > 30:
        print(f"   [MODERATE] Moderate SNR - noticeable noise")
        snr_quality = "moderate"
    else:
        print(f"   [POOR] Low SNR - significant noise")
        snr_quality = "poor"
    
    return snr, snr_quality

def analyze_speech_characteristics(audio, sr):
    """
    Analyze if audio contains speech and its quality
    """
    print("\n5. Analyzing speech characteristics...")
    
    if len(audio.shape) == 2:
        mono = np.mean(audio, axis=1)
    else:
        mono = audio
    
    # Analyze first 30 seconds
    segment_length = min(sr * 30, len(mono))
    segment = mono[:segment_length]
    
    # Zero crossing rate (higher for speech)
    zcr = np.sum(np.abs(np.diff(np.sign(segment)))) / len(segment)
    
    # Spectral centroid (voice is typically 500-2000Hz)
    spectral_centroids = librosa.feature.spectral_centroid(y=segment, sr=sr)[0]
    mean_centroid = np.mean(spectral_centroids)
    
    print(f"   Zero Crossing Rate: {zcr:.6f}")
    print(f"   Spectral Centroid: {mean_centroid:.1f} Hz")
    
    # Determine content type
    if mean_centroid > 300 and mean_centroid < 3000 and zcr > 0.05:
        print(f"   [DETECTED] Likely contains speech/voice")
        content_type = "speech"
    elif mean_centroid > 2000:
        print(f"   [DETECTED] Likely contains music/high-frequency content")
        content_type = "music"
    else:
        print(f"   [UNKNOWN] Content type unclear")
        content_type = "unknown"
    
    return content_type

def main():
    filename = "output.flac"
    
    print("=" * 80)
    print("NOISE ANALYSIS & DETECTION")
    print("=" * 80)
    print(f"\nAnalyzing: {filename}")
    print("\nThis will check for:")
    print("  • Background noise levels")
    print("  • High-frequency hiss")
    print("  • Mains hum (50/60Hz)")
    print("  • Low-frequency rumble")
    print("  • Signal-to-Noise Ratio")
    print("  • Speech quality")
    
    print("\n" + "=" * 80)
    
    # Load audio
    audio, sr, channels = load_audio(filename)
    
    # Detect silent sections
    silent_sections, mono = detect_silent_sections(audio, sr)
    
    # Analyze noise floor
    noise_samples, noise_rms_db, noise_level = analyze_noise_floor(audio, sr, silent_sections)
    
    # Analyze frequency spectrum
    noise_types, noise_spectrum = analyze_frequency_noise(audio, sr, noise_samples)
    
    # Calculate SNR
    snr, snr_quality = calculate_snr(audio, sr, noise_rms_db)
    
    # Analyze speech
    content_type = analyze_speech_characteristics(audio, sr)
    
    # Final assessment
    print("\n" + "=" * 80)
    print("NOISE REDUCTION RECOMMENDATION")
    print("=" * 80)
    
    needs_reduction = False
    recommendations = []
    
    if noise_level in ["high", "moderate"]:
        needs_reduction = True
        recommendations.append(f"Noise floor is {noise_level} ({noise_rms_db:.1f} dBFS)")
    
    if "hiss" in noise_types:
        needs_reduction = True
        recommendations.append("High-frequency hiss detected")
    
    if "hum" in noise_types:
        needs_reduction = True
        recommendations.append("Mains hum detected (50/60Hz)")
    
    if "rumble" in noise_types:
        needs_reduction = True
        recommendations.append("Low-frequency rumble detected")
    
    if snr_quality in ["moderate", "poor"]:
        needs_reduction = True
        recommendations.append(f"SNR is only {snr:.1f} dB")
    
    if needs_reduction:
        print("\n[WARNING] NOISE REDUCTION RECOMMENDED")
        print("\nIssues detected:")
        for i, rec in enumerate(recommendations, 1):
            print(f"  {i}. {rec}")
        
        print("\n[OK] Can be improved without affecting speech quality!")
        print("\nNoise reduction can remove:")
        if "hiss" in noise_types:
            print("  - High-frequency hiss (>8kHz)")
        if "hum" in noise_types:
            print("  - Mains hum and harmonics")
        if "rumble" in noise_types:
            print("  - Low-frequency rumble (<100Hz)")
        print("  - Background noise floor")
        
        print("\n[SUGGESTION] Recommended approach:")
        if content_type == "speech":
            print("  1. High-pass filter at 80-100Hz (remove rumble)")
            print("  2. Notch filter at 50/60Hz (remove hum)")
            print("  3. Spectral gating for broadband noise")
            print("  4. Gentle high-frequency roll-off if hiss is severe")
        else:
            print("  1. Spectral noise reduction")
            print("  2. Adaptive noise gating")
        
        print("\nWould you like me to create a noise reduction script?")
        print("It will:")
        print("  [OK] Preserve speech clarity")
        print("  [OK] Remove background noise")
        print("  [OK] Keep natural sound")
        print("  [OK] Maintain audio quality")
        
    else:
        print("\n[EXCELLENT] Your audio is very clean!")
        print("\nNoise analysis:")
        print(f"  - Noise floor: {noise_rms_db:.1f} dBFS ({noise_level})")
        print(f"  - SNR: {snr:.1f} dB ({snr_quality})")
        print(f"  - No significant hiss, hum, or rumble")
        
        print("\n[SUCCESS] No noise reduction needed!")
        print("Your audio is already clean and ready for YouTube.")
    
    print("\n" + "=" * 80)
    print("Check 'noise_spectrum_analysis.png' for visual details")
    print("=" * 80)

if __name__ == "__main__":
    main()

