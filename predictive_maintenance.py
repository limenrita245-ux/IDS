import numpy as np
from analysis import VibrationAnalyzer

class MaintenancePredictor:
    """
    Class for predicting maintenance needs based on vibration patterns.
    """

    def __init__(self, analyzer=None):
        self.analyzer = analyzer if analyzer else VibrationAnalyzer()

        # Thresholds for maintenance alerts (these would be calibrated with real data)
        self.thresholds = {
            'high_freq_ratio': 0.3,  # High frequency content threshold
            'rms_acceleration': 5.0,  # RMS acceleration threshold (m/s²)
            'dominant_freq_change': 0.2,  # Change in dominant frequency threshold
            'risk_score': 7.0  # Overall risk score threshold
        }

    def detect_spring_failure(self, vibration_data, baseline_data=None):
        """
        Detect potential spring failure based on vibration patterns.

        Parameters:
        vibration_data: dict with current vibration measurements
        baseline_data: dict with baseline (healthy) measurements

        Returns:
        failure_probability, indicators
        """
        indicators = {}

        # Analyze frequency content
        body_acc = vibration_data['body_acceleration']
        freq_body, mag_body = self.analyzer.perform_fft(body_acc)

        # High frequency content indicates spring degradation
        high_freq_mask = freq_body > 10
        high_freq_ratio = np.sum(mag_body[high_freq_mask]) / np.sum(mag_body)

        indicators['high_freq_ratio'] = high_freq_ratio

        # RMS acceleration
        rms_acc = np.sqrt(np.mean(body_acc**2))
        indicators['rms_acceleration'] = rms_acc

        # Dominant frequency shift (compared to baseline)
        if baseline_data:
            baseline_freq, _ = self.analyzer.perform_fft(baseline_data['body_acceleration'])
            dom_freq_current, _ = self.analyzer.find_dominant_frequencies(freq_body, mag_body)
            dom_freq_baseline, _ = self.analyzer.find_dominant_frequencies(baseline_freq, baseline_data['magnitudes'] if 'magnitudes' in baseline_data else np.ones_like(baseline_freq))

            if len(dom_freq_current) > 0 and len(dom_freq_baseline) > 0:
                freq_change = abs(dom_freq_current[0] - dom_freq_baseline[0]) / dom_freq_baseline[0]
                indicators['dominant_freq_change'] = freq_change
            else:
                indicators['dominant_freq_change'] = 0

        # Calculate failure probability
        failure_prob = 0

        if high_freq_ratio > self.thresholds['high_freq_ratio']:
            failure_prob += 0.4

        if rms_acc > self.thresholds['rms_acceleration']:
            failure_prob += 0.3

        if 'dominant_freq_change' in indicators and indicators['dominant_freq_change'] > self.thresholds['dominant_freq_change']:
            failure_prob += 0.3

        failure_prob = min(failure_prob, 1.0)

        return failure_prob, indicators

    def detect_damper_failure(self, vibration_data, baseline_data=None):
        """
        Detect potential damper failure based on vibration patterns.

        Parameters:
        vibration_data: dict with current vibration measurements
        baseline_data: dict with baseline (healthy) measurements

        Returns:
        failure_probability, indicators
        """
        indicators = {}

        # Damper failure often shows in wheel-body relative motion
        wheel_acc = vibration_data['wheel_acceleration']
        body_acc = vibration_data['body_acceleration']

        # Calculate relative acceleration
        relative_acc = wheel_acc - body_acc

        # FFT of relative motion
        freq_rel, mag_rel = self.analyzer.perform_fft(relative_acc)

        # Damper failure shows increased low-frequency content
        low_freq_mask = (freq_rel > 1) & (freq_rel < 5)
        low_freq_ratio = np.sum(mag_rel[low_freq_mask]) / np.sum(mag_rel)

        indicators['low_freq_ratio'] = low_freq_ratio

        # RMS of relative acceleration
        rms_relative = np.sqrt(np.mean(relative_acc**2))
        indicators['rms_relative_acceleration'] = rms_relative

        # Damping ratio estimation (simplified)
        # This would require more sophisticated analysis in practice
        damping_indicator = np.mean(np.abs(relative_acc)) / np.max(np.abs(relative_acc))
        indicators['damping_indicator'] = damping_indicator

        # Calculate failure probability
        failure_prob = 0

        if low_freq_ratio > 0.5:  # Threshold for low freq content
            failure_prob += 0.4

        if rms_relative > 8.0:  # Threshold for relative RMS
            failure_prob += 0.3

        if damping_indicator < 0.3:  # Threshold for damping indicator
            failure_prob += 0.3

        failure_prob = min(failure_prob, 1.0)

        return failure_prob, indicators

    def predict_maintenance_schedule(self, current_data, historical_data=None):
        """
        Predict maintenance schedule based on current and historical data.

        Parameters:
        current_data: dict with current vibration measurements
        historical_data: list of dicts with historical measurements

        Returns:
        maintenance_recommendations
        """
        recommendations = {
            'spring_maintenance': {'probability': 0, 'urgency': 'low', 'estimated_days': None},
            'damper_maintenance': {'probability': 0, 'urgency': 'low', 'estimated_days': None},
            'general_inspection': {'recommended': False, 'reason': None}
        }

        # Analyze spring condition
        spring_prob, spring_indicators = self.detect_spring_failure(current_data)
        recommendations['spring_maintenance']['probability'] = spring_prob

        if spring_prob > 0.7:
            recommendations['spring_maintenance']['urgency'] = 'high'
            recommendations['spring_maintenance']['estimated_days'] = 30
        elif spring_prob > 0.4:
            recommendations['spring_maintenance']['urgency'] = 'medium'
            recommendations['spring_maintenance']['estimated_days'] = 90
        else:
            recommendations['spring_maintenance']['urgency'] = 'low'
            recommendations['spring_maintenance']['estimated_days'] = 180

        # Analyze damper condition
        damper_prob, damper_indicators = self.detect_damper_failure(current_data)
        recommendations['damper_maintenance']['probability'] = damper_prob

        if damper_prob > 0.7:
            recommendations['damper_maintenance']['urgency'] = 'high'
            recommendations['damper_maintenance']['estimated_days'] = 30
        elif damper_prob > 0.4:
            recommendations['damper_maintenance']['urgency'] = 'medium'
            recommendations['damper_maintenance']['estimated_days'] = 90
        else:
            recommendations['damper_maintenance']['urgency'] = 'low'
            recommendations['damper_maintenance']['estimated_days'] = 180

        # General inspection recommendation
        risk_score, _ = self.analyzer.analyze_vibration_risk(
            current_data['body_acceleration'],
            current_data['wheel_acceleration'],
            current_data.get('speed', 20)
        )

        if risk_score > self.thresholds['risk_score']:
            recommendations['general_inspection']['recommended'] = True
            recommendations['general_inspection']['reason'] = f"High vibration risk score: {risk_score:.1f}"

        return recommendations

    def generate_maintenance_report(self, recommendations):
        """
        Generate a human-readable maintenance report.

        Parameters:
        recommendations: dict with maintenance recommendations

        Returns:
        report string
        """
        report = "Motorcycle Suspension Maintenance Report\n"
        report += "=" * 50 + "\n\n"

        for component, data in recommendations.items():
            if component == 'general_inspection':
                if data['recommended']:
                    report += f"GENERAL INSPECTION RECOMMENDED: {data['reason']}\n\n"
                continue

            prob = data['probability']
            urgency = data['urgency']
            days = data['estimated_days']

            report += f"{component.upper().replace('_', ' ')}:\n"
            report += f"  Failure Probability: {prob:.1%}\n"
            report += f"  Urgency: {urgency.upper()}\n"
            if days:
                report += f"  Recommended Maintenance: Within {days} days\n"
            report += "\n"

        return report
