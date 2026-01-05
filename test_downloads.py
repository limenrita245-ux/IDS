#!/usr/bin/env python3
"""
Test script for download functionality in the motorcycle suspension analyzer.
Tests PDF, Word, and JSON report generation.
"""

import json
import numpy as np
import pandas as pd
from io import BytesIO
import matplotlib.pyplot as plt

# Import the application modules
from suspension_model import SuspensionModel
from simulation import SuspensionSimulator
from analysis import VibrationAnalyzer

def test_download_functionality():
    """Test all download functionality"""

    print("🧪 Testing Download Functionality")
    print("=" * 50)

    # Set up test parameters
    m1, m2 = 50, 200  # kg
    k1, k2 = 25000, 50000  # N/m
    c1, c2 = 1500, 2500  # Ns/m
    speed = 72  # km/h
    load_factor = 1.0
    road_roughness = 0.01

    print(f"Test Parameters:")
    print(f"  Wheel Mass: {m1} kg, Body Mass: {m2} kg")
    print(f"  Speed: {speed} km/h, Load Factor: {load_factor}")
    print(f"  Road Roughness: {road_roughness}")
    print()

    # Create model and simulator
    model = SuspensionModel(m1, m2, k1, k2, c1, c2)
    simulator = SuspensionSimulator(model)
    analyzer = VibrationAnalyzer()

    # Run simulation
    print("Running simulation...")
    speed_ms = speed / 3.6
    t_span = np.linspace(0, 10, 1000)
    results = simulator.simulate_response(t_span, speed_ms, load_factor, road_roughness)

    # Frequency analysis
    freq_body, mag_body = analyzer.perform_fft(results['body_acceleration'])
    freq_wheel, mag_wheel = analyzer.perform_fft(results['wheel_acceleration'])

    # Risk analysis
    risk_score, risk_factors = analyzer.analyze_vibration_risk(
        results['body_acceleration'],
        results['wheel_acceleration'],
        speed_ms
    )

    print(f"Analysis Results:")
    print(f"  Risk Score: {risk_score:.2f}/10")
    print(f"  RMS Body Acceleration: {risk_factors['rms_body_acc']:.2f} m/s²")
    print(f"  Dominant Frequency: {risk_factors['dominant_freq_body']:.1f} Hz")
    print()

    # Test PDF generation
    print("Testing PDF Report Generation...")
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors

        # Import the PDF generation function
        exec(open('app.py').read(), globals())

        analysis_results = {
            'risk_score': risk_score,
            'risk_factors': risk_factors
        }

        system_params = {
            'm1': m1, 'm2': m2, 'k1': k1, 'k2': k2,
            'c1': c1, 'c2': c2
        }

        simulation_params = {
            'speed': speed,
            'load_factor': load_factor,
            'road_roughness': road_roughness
        }

        # Create test plot
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5))
        ax1.plot(freq_body, mag_body, linewidth=2)
        ax1.set_xlabel('Frequency (Hz)')
        ax1.set_ylabel('Magnitude')
        ax1.set_title('Body Acceleration Spectrum')
        ax1.grid(True, alpha=0.3)
        ax1.set_xlim(0, 50)

        ax2.plot(freq_wheel, mag_wheel, linewidth=2, color='orange')
        ax2.set_xlabel('Frequency (Hz)')
        ax2.set_ylabel('Magnitude')
        ax2.set_title('Wheel Acceleration Spectrum')
        ax2.grid(True, alpha=0.3)
        ax2.set_xlim(0, 50)

        plt.tight_layout()

        pdf_buffer = generate_pdf_report(analysis_results, system_params, simulation_params, fig)
        pdf_size = len(pdf_buffer.getvalue())
        print(f"  ✅ PDF Report Generated: {pdf_size} bytes")

        # Save PDF for inspection
        with open('test_vibration_analysis_report.pdf', 'wb') as f:
            f.write(pdf_buffer.getvalue())
        print("  📁 PDF saved as 'test_vibration_analysis_report.pdf'")

    except Exception as e:
        print(f"  ❌ PDF Generation Failed: {e}")

    # Test Word generation
    print("\nTesting Word Report Generation...")
    try:
        from docx import Document
        from docx.shared import Inches

        word_buffer = generate_word_report(analysis_results, system_params, simulation_params, fig)
        word_size = len(word_buffer.getvalue())
        print(f"  ✅ Word Report Generated: {word_size} bytes")

        # Save Word document for inspection
        with open('test_vibration_analysis_report.docx', 'wb') as f:
            f.write(word_buffer.getvalue())
        print("  📁 Word document saved as 'test_vibration_analysis_report.docx'")

    except Exception as e:
        print(f"  ❌ Word Generation Failed: {e}")

    # Test JSON data export
    print("\nTesting JSON Data Export...")
    try:
        # Prepare comprehensive analysis data for future use
        analysis_data = {
            "metadata": {
                "timestamp": str(pd.Timestamp.now()),
                "app_version": "1.0.0",
                "analysis_type": "vibration_analysis"
            },
            "system_parameters": system_params,
            "simulation_parameters": simulation_params,
            "analysis_results": {
                "risk_score": float(risk_score),
                "risk_factors": {k: float(v) if isinstance(v, (np.floating, np.integer)) else v
                               for k, v in risk_factors.items()},
                "frequency_analysis": {
                    "body_frequencies": freq_body.tolist(),
                    "body_magnitudes": mag_body.tolist(),
                    "wheel_frequencies": freq_wheel.tolist(),
                    "wheel_magnitudes": mag_wheel.tolist()
                }
            },
            "time_domain_data": {
                "time": results['time'].tolist(),
                "wheel_displacement": results['wheel_displacement'].tolist(),
                "body_displacement": results['body_displacement'].tolist(),
                "wheel_velocity": results['wheel_velocity'].tolist(),
                "body_velocity": results['body_velocity'].tolist(),
                "wheel_acceleration": results['wheel_acceleration'].tolist(),
                "body_acceleration": results['body_acceleration'].tolist(),
                "road_input": results['road_input'].tolist()
            }
        }

        json_data = json.dumps(analysis_data, indent=2)
        json_size = len(json_data.encode('utf-8'))
        print(f"  ✅ JSON Data Generated: {json_size} bytes")

        # Save JSON for inspection
        with open('test_vibration_analysis_data.json', 'w') as f:
            f.write(json_data)
        print("  📁 JSON data saved as 'test_vibration_analysis_data.json'")

        # Validate JSON structure
        loaded_data = json.loads(json_data)
        required_keys = ['metadata', 'system_parameters', 'simulation_parameters',
                        'analysis_results', 'time_domain_data']
        missing_keys = [key for key in required_keys if key not in loaded_data]
        if missing_keys:
            print(f"  ⚠️  Missing keys in JSON: {missing_keys}")
        else:
            print("  ✅ JSON structure is valid")

        # Check data integrity
        time_points = len(loaded_data['time_domain_data']['time'])
        print(f"  📊 Time domain data contains {time_points} data points")

    except Exception as e:
        print(f"  ❌ JSON Export Failed: {e}")

    plt.close('all')  # Clean up plots

    print("\n" + "=" * 50)
    print("🧪 Testing Complete")
    print("\nTest files generated:")
    print("  - test_vibration_analysis_report.pdf")
    print("  - test_vibration_analysis_report.docx")
    print("  - test_vibration_analysis_data.json")
    print("\nPlease inspect these files to verify content accuracy.")

if __name__ == "__main__":
    test_download_functionality()
