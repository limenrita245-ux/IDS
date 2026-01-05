import numpy as np
from scipy import fft

class VibrationAnalyzer:
    """
    Class for analyzing vibration data from suspension systems.
    Provides frequency domain analysis and risk assessment.
    """

    def __init__(self, sampling_rate=100):
        """
        Initialize the vibration analyzer.

        Parameters:
        sampling_rate: sampling frequency (Hz)
        """
        self.sampling_rate = sampling_rate

    def perform_fft(self, signal, n_fft=None):
        """
        Perform Fast Fourier Transform on a signal.

        Parameters:
        signal: time domain signal
        n_fft: number of FFT points (default: length of signal)

        Returns:
        frequencies, magnitudes
        """
        if n_fft is None:
            n_fft = len(signal)

        # Perform FFT
        fft_result = fft.fft(signal, n=n_fft)
        freqs = fft.fftfreq(n_fft, d=1/self.sampling_rate)

        # Get positive frequencies only
        positive_freq_mask = freqs >= 0
        freqs = freqs[positive_freq_mask]
        magnitudes = np.abs(fft_result[positive_freq_mask])

        # Normalize by signal length
        magnitudes = magnitudes / len(signal)

        return freqs, magnitudes

    def find_dominant_frequencies(self, frequencies, magnitudes, top_n=3):
        """
        Find the dominant frequencies in the spectrum.

        Parameters:
        frequencies: frequency array
        magnitudes: magnitude array
        top_n: number of top frequencies to return

        Returns:
        dominant_frequencies, dominant_magnitudes
        """
        # Sort by magnitude (descending)
        sorted_indices = np.argsort(magnitudes)[::-1]

        # Get top N frequencies (excluding DC component if present)
        dominant_indices = []
        for idx in sorted_indices:
            if frequencies[idx] > 0.1:  # Exclude very low frequencies
                dominant_indices.append(idx)
            if len(dominant_indices) >= top_n:
                break

        dominant_freqs = frequencies[dominant_indices]
        dominant_mags = magnitudes[dominant_indices]

        return dominant_freqs, dominant_mags

    def calculate_rms(self, signal):
        """
        Calculate Root Mean Square of a signal.

        Parameters:
        signal: input signal

        Returns:
        RMS value
        """
        return np.sqrt(np.mean(signal**2))

    def calculate_crest_factor(self, signal):
        """
        Calculate crest factor (peak/rms) of a signal.

        Parameters:
        signal: input signal

        Returns:
        crest factor
        """
        rms = self.calculate_rms(signal)
        peak = np.max(np.abs(signal))
        return peak / rms if rms > 0 else 0

    def analyze_frequency_bands(self, frequencies, magnitudes, bands=None):
        """
        Analyze vibration energy in different frequency bands.

        Parameters:
        frequencies: frequency array
        magnitudes: magnitude array
        bands: dict of frequency band definitions

        Returns:
        dict with band energies
        """
        if bands is None:
            # Default frequency bands for motorcycle analysis
            bands = {
                'low': (0, 5),      # Low frequency (road input)
                'mid': (5, 15),     # Mid frequency (body resonances)
                'high': (15, 30),   # High frequency (wheel hop, harshness)
                'very_high': (30, 50)  # Very high frequency (noise)
            }

        band_energies = {}

        for band_name, (f_min, f_max) in bands.items():
            # Find frequencies in this band
            band_mask = (frequencies >= f_min) & (frequencies <= f_max)
            band_energy = np.sum(magnitudes[band_mask]**2)
            band_energies[band_name] = band_energy

        return band_energies

    def analyze_vibration_risk(self, body_acceleration, wheel_acceleration, speed):
        """
        Analyze vibration risk based on acceleration data and riding conditions.

        Parameters:
        body_acceleration: body acceleration signal
        wheel_acceleration: wheel acceleration signal
        speed: vehicle speed (m/s)

        Returns:
        risk_score, risk_factors
        """
        risk_factors = {}

        # RMS accelerations
        rms_body = self.calculate_rms(body_acceleration)
        rms_wheel = self.calculate_rms(wheel_acceleration)

        risk_factors['rms_body_acc'] = rms_body
        risk_factors['rms_wheel_acc'] = rms_wheel

        # Crest factors
        crest_body = self.calculate_crest_factor(body_acceleration)
        crest_wheel = self.calculate_crest_factor(wheel_acceleration)

        risk_factors['crest_body'] = crest_body
        risk_factors['crest_wheel'] = crest_wheel

        # Frequency analysis
        freq_body, mag_body = self.perform_fft(body_acceleration)
        freq_wheel, mag_wheel = self.perform_fft(wheel_acceleration)

        # Dominant frequencies
        dom_freq_body, _ = self.find_dominant_frequencies(freq_body, mag_body, top_n=1)
        dom_freq_wheel, _ = self.find_dominant_frequencies(freq_wheel, mag_wheel, top_n=1)

        risk_factors['dominant_freq_body'] = dom_freq_body[0] if len(dom_freq_body) > 0 else 0
        risk_factors['dominant_freq_wheel'] = dom_freq_wheel[0] if len(dom_freq_wheel) > 0 else 0

        # Frequency band analysis
        bands_body = self.analyze_frequency_bands(freq_body, mag_body)
        bands_wheel = self.analyze_frequency_bands(freq_wheel, mag_wheel)

        risk_factors['high_freq_energy_body'] = bands_body.get('high', 0) + bands_body.get('very_high', 0)
        risk_factors['high_freq_energy_wheel'] = bands_wheel.get('high', 0) + bands_wheel.get('very_high', 0)

        # Speed-dependent risk assessment
        # Higher speeds amplify vibration effects
        speed_factor = min(speed / 30, 2.0)  # Normalize to reference speed of 30 m/s

        # Calculate risk score (0-10 scale)
        # Components: RMS acceleration, crest factor, high frequency content, speed
        rms_risk = min(rms_body / 2.0, 3)  # Max 3 points for RMS > 2 m/s²
        crest_risk = min((crest_body - 3) / 2, 2) if crest_body > 3 else 0  # Crest > 3 indicates impacts
        freq_risk = min(risk_factors['high_freq_energy_body'] * 1000, 3)  # High freq energy
        speed_risk = speed_factor * 2  # Speed amplification

        risk_score = rms_risk + crest_risk + freq_risk + speed_risk
        risk_score = min(max(risk_score, 0), 10)  # Clamp to 0-10

        return risk_score, risk_factors

    def detect_resonance(self, frequencies, magnitudes, natural_freqs, tolerance=0.5):
        """
        Detect if any natural frequencies are excited in the vibration spectrum.

        Parameters:
        frequencies: frequency array
        magnitudes: magnitude array
        natural_freqs: list of natural frequencies (Hz)
        tolerance: frequency tolerance for resonance detection (Hz)

        Returns:
        resonance_info: dict with resonance detection results
        """
        resonance_info = {}

        for i, nat_freq in enumerate(natural_freqs):
            # Find frequencies within tolerance
            freq_mask = np.abs(frequencies - nat_freq) <= tolerance
            if np.any(freq_mask):
                peak_magnitude = np.max(magnitudes[freq_mask])
                resonance_info[f'resonance_mode_{i+1}'] = {
                    'natural_freq': nat_freq,
                    'excited_freq': frequencies[np.argmax(magnitudes * freq_mask)],
                    'magnitude': peak_magnitude,
                    'is_resonant': True
                }
            else:
                resonance_info[f'resonance_mode_{i+1}'] = {
                    'natural_freq': nat_freq,
                    'is_resonant': False
                }

        return resonance_info

    def generate_vibration_report(self, analysis_results):
        """
        Generate a human-readable vibration analysis report.

        Parameters:
        analysis_results: dict with analysis results

        Returns:
        report string
        """
        report = "VIBRATION ANALYSIS REPORT\n"
        report += "=" * 40 + "\n\n"

        if 'risk_score' in analysis_results:
            risk_score = analysis_results['risk_score']
            report += f"Overall Vibration Risk Score: {risk_score:.1f}/10\n"

            if risk_score < 3:
                report += "Risk Level: LOW - Good vibration comfort\n"
            elif risk_score < 6:
                report += "Risk Level: MODERATE - Acceptable vibration levels\n"
            elif risk_score < 8:
                report += "Risk Level: HIGH - Poor comfort, potential safety concerns\n"
            else:
                report += "Risk Level: VERY HIGH - Immediate attention required\n"

            report += "\n"

        if 'risk_factors' in analysis_results:
            factors = analysis_results['risk_factors']
            report += "Key Vibration Factors:\n"
            report += f"  RMS Body Acceleration: {factors.get('rms_body_acc', 0):.2f} m/s²\n"
            report += f"  RMS Wheel Acceleration: {factors.get('rms_wheel_acc', 0):.2f} m/s²\n"
            report += f"  Body Crest Factor: {factors.get('crest_body', 0):.2f}\n"
            report += f"  Dominant Body Frequency: {factors.get('dominant_freq_body', 0):.1f} Hz\n"
            report += f"  High Frequency Energy (Body): {factors.get('high_freq_energy_body', 0):.4f}\n"
            report += "\n"

        if 'resonance_info' in analysis_results:
            resonance = analysis_results['resonance_info']
            report += "Resonance Analysis:\n"
            for mode, info in resonance.items():
                if info.get('is_resonant', False):
                    report += f"  ⚠️  {mode.upper()}: Resonance detected at {info['excited_freq']:.1f} Hz "
                    report += f"(Natural: {info['natural_freq']:.1f} Hz)\n"
                else:
                    report += f"  ✓  {mode.upper()}: No resonance detected\n"
            report += "\n"

        if 'band_energies' in analysis_results:
            bands = analysis_results['band_energies']
            report += "Frequency Band Energies:\n"
            for band, energy in bands.items():
                report += f"  {band.capitalize()}: {energy:.4f}\n"

        return report
