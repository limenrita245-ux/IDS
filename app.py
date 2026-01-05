import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from docx import Document
from docx.shared import Inches
from suspension_model import SuspensionModel
from simulation import SuspensionSimulator
from analysis import VibrationAnalyzer
from predictive_maintenance import MaintenancePredictor

# Page configuration
st.set_page_config(
    page_title="Motorcycle Suspension Analyzer",
    page_icon="🏍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title and description
st.title("🏍️ Motorcycle Suspension Vibration Analyzer")
st.markdown("""
This application analyzes motorcycle suspension behavior, predicts vibrations, and provides maintenance recommendations.
Use the sidebar to adjust parameters and explore different scenarios.
""")

# Sidebar for parameters
st.sidebar.header("Suspension Parameters")

# Basic parameters
st.sidebar.subheader("System Parameters")
m1 = st.sidebar.slider("Wheel Mass (kg)", 30, 80, 50, 5)
m2 = st.sidebar.slider("Body Mass (kg)", 150, 300, 200, 10)
k1 = st.sidebar.slider("Tire Stiffness (N/m)", 15000, 35000, 25000, 1000)
k2 = st.sidebar.slider("Suspension Stiffness (N/m)", 30000, 70000, 50000, 2000)
c1 = st.sidebar.slider("Tire Damping (Ns/m)", 500, 2500, 1500, 100)
c2 = st.sidebar.slider("Suspension Damping (Ns/m)", 1000, 4000, 2500, 100)

# Simulation parameters
st.sidebar.subheader("Simulation Parameters")
speed = st.sidebar.slider("Speed (km/h)", 10, 120, 72, 5)
load_factor = st.sidebar.slider("Load Factor", 0.5, 2.0, 1.0, 0.1)
road_roughness = st.sidebar.slider("Road Roughness", 0.001, 0.05, 0.01, 0.001)

# Convert speed to m/s
speed_ms = speed / 3.6

# Create model and simulator
model = SuspensionModel(m1, m2, k1, k2, c1, c2)
simulator = SuspensionSimulator(model)
analyzer = VibrationAnalyzer()
predictor = MaintenancePredictor(analyzer)

# Report generation functions
def generate_pdf_report(analysis_results, system_params, simulation_params, fig):
    """Generate PDF report for vibration analysis"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=30,
    )

    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=12,
    )

    story = []

    # Title
    story.append(Paragraph("Motorcycle Suspension Vibration Analysis Report", title_style))
    story.append(Spacer(1, 12))

    # System Parameters
    story.append(Paragraph("System Parameters", heading_style))
    param_data = [
        ["Parameter", "Value"],
        ["Wheel Mass", f"{system_params['m1']} kg"],
        ["Body Mass", f"{system_params['m2']} kg"],
        ["Tire Stiffness", f"{system_params['k1']:,} N/m"],
        ["Suspension Stiffness", f"{system_params['k2']:,} N/m"],
        ["Tire Damping", f"{system_params['c1']} Ns/m"],
        ["Suspension Damping", f"{system_params['c2']} Ns/m"],
    ]
    param_table = Table(param_data)
    param_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(param_table)
    story.append(Spacer(1, 20))

    # Simulation Parameters
    story.append(Paragraph("Simulation Parameters", heading_style))
    sim_data = [
        ["Parameter", "Value"],
        ["Speed", f"{simulation_params['speed']} km/h"],
        ["Load Factor", f"{simulation_params['load_factor']}"],
        ["Road Roughness", f"{simulation_params['road_roughness']}"],
    ]
    sim_table = Table(sim_data)
    sim_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(sim_table)
    story.append(Spacer(1, 20))

    # Risk Assessment
    story.append(Paragraph("Risk Assessment", heading_style))
    risk_score = analysis_results['risk_score']
    risk_factors = analysis_results['risk_factors']

    risk_text = f"Overall Vibration Risk Score: {risk_score:.1f}/10\n\n"
    if risk_score < 3:
        risk_text += "Risk Level: LOW - Good vibration comfort\n"
    elif risk_score < 6:
        risk_text += "Risk Level: MODERATE - Acceptable vibration levels\n"
    elif risk_score < 8:
        risk_text += "Risk Level: HIGH - Poor comfort, potential safety concerns\n"
    else:
        risk_text += "Risk Level: VERY HIGH - Immediate attention required\n"

    story.append(Paragraph(risk_text, styles['Normal']))
    story.append(Spacer(1, 12))

    # Key Factors
    story.append(Paragraph("Key Vibration Factors", heading_style))
    factors_data = [
        ["Factor", "Value"],
        ["RMS Body Acceleration", f"{risk_factors['rms_body_acc']:.2f} m/s²"],
        ["RMS Wheel Acceleration", f"{risk_factors['rms_wheel_acc']:.2f} m/s²"],
        ["Body Crest Factor", f"{risk_factors['crest_body']:.2f}"],
        ["Dominant Body Frequency", f"{risk_factors['dominant_freq_body']:.1f} Hz"],
        ["High Frequency Energy (Body)", f"{risk_factors['high_freq_energy_body']:.4f}"],
    ]
    factors_table = Table(factors_data)
    factors_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(factors_table)
    story.append(Spacer(1, 20))

    # Save plot to buffer and add to PDF
    plot_buffer = BytesIO()
    fig.savefig(plot_buffer, format='png', dpi=300, bbox_inches='tight')
    plot_buffer.seek(0)
    story.append(Paragraph("Frequency Spectrum Analysis", heading_style))
    story.append(Image(plot_buffer, width=500, height=200))

    doc.build(story)
    buffer.seek(0)
    return buffer

def generate_word_report(analysis_results, system_params, simulation_params, fig):
    """Generate Word document report for vibration analysis"""
    doc = Document()
    doc.add_heading('Motorcycle Suspension Vibration Analysis Report', 0)

    # System Parameters
    doc.add_heading('System Parameters', level=1)
    table = doc.add_table(rows=1, cols=2)
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Parameter'
    hdr_cells[1].text = 'Value'

    params = [
        ('Wheel Mass', f"{system_params['m1']} kg"),
        ('Body Mass', f"{system_params['m2']} kg"),
        ('Tire Stiffness', f"{system_params['k1']:,} N/m"),
        ('Suspension Stiffness', f"{system_params['k2']:,} N/m"),
        ('Tire Damping', f"{system_params['c1']} Ns/m"),
        ('Suspension Damping', f"{system_params['c2']} Ns/m"),
    ]

    for param, value in params:
        row_cells = table.add_row().cells
        row_cells[0].text = param
        row_cells[1].text = value

    # Simulation Parameters
    doc.add_heading('Simulation Parameters', level=1)
    table = doc.add_table(rows=1, cols=2)
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Parameter'
    hdr_cells[1].text = 'Value'

    sim_params = [
        ('Speed', f"{simulation_params['speed']} km/h"),
        ('Load Factor', f"{simulation_params['load_factor']}"),
        ('Road Roughness', f"{simulation_params['road_roughness']}"),
    ]

    for param, value in sim_params:
        row_cells = table.add_row().cells
        row_cells[0].text = param
        row_cells[1].text = value

    # Risk Assessment
    doc.add_heading('Risk Assessment', level=1)
    risk_score = analysis_results['risk_score']
    risk_factors = analysis_results['risk_factors']

    risk_text = f"Overall Vibration Risk Score: {risk_score:.1f}/10\n\n"
    if risk_score < 3:
        risk_text += "Risk Level: LOW - Good vibration comfort\n"
    elif risk_score < 6:
        risk_text += "Risk Level: MODERATE - Acceptable vibration levels\n"
    elif risk_score < 8:
        risk_text += "Risk Level: HIGH - Poor comfort, potential safety concerns\n"
    else:
        risk_text += "Risk Level: VERY HIGH - Immediate attention required\n"

    doc.add_paragraph(risk_text)

    # Key Factors
    doc.add_heading('Key Vibration Factors', level=1)
    table = doc.add_table(rows=1, cols=2)
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Factor'
    hdr_cells[1].text = 'Value'

    factors = [
        ('RMS Body Acceleration', f"{risk_factors['rms_body_acc']:.2f} m/s²"),
        ('RMS Wheel Acceleration', f"{risk_factors['rms_wheel_acc']:.2f} m/s²"),
        ('Body Crest Factor', f"{risk_factors['crest_body']:.2f}"),
        ('Dominant Body Frequency', f"{risk_factors['dominant_freq_body']:.1f} Hz"),
        ('High Frequency Energy (Body)', f"{risk_factors['high_freq_energy_body']:.4f}"),
    ]

    for factor, value in factors:
        row_cells = table.add_row().cells
        row_cells[0].text = factor
        row_cells[1].text = value

    # Save plot and add to document
    plot_buffer = BytesIO()
    fig.savefig(plot_buffer, format='png', dpi=300, bbox_inches='tight')
    plot_buffer.seek(0)

    doc.add_heading('Frequency Spectrum Analysis', level=1)
    doc.add_picture(plot_buffer, width=Inches(6))

    # Save to buffer
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer

# Main content
tab1, tab2, tab3, tab4 = st.tabs(["📊 Simulation Results", "🔍 Vibration Analysis", "🔧 Maintenance", "📈 Parametric Study"])

with tab1:
    st.header("Suspension Simulation Results")

    # Run simulation
    if st.button("Run Simulation", type="primary"):
        with st.spinner("Running simulation..."):
            t_span = np.linspace(0, 10, 1000)
            results = simulator.simulate_response(t_span, speed_ms, load_factor, road_roughness)

        # Display results
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Time Domain Response")

            # Plot displacements
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 8))

            ax1.plot(results['time'], results['wheel_displacement'], label='Wheel', linewidth=2)
            ax1.plot(results['time'], results['body_displacement'], label='Body', linewidth=2)
            ax1.plot(results['time'], results['road_input'], label='Road', alpha=0.7, linewidth=1)
            ax1.set_ylabel('Displacement (m)')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            ax1.set_title('Displacement Response')

            ax2.plot(results['time'], results['wheel_velocity'], label='Wheel', linewidth=2)
            ax2.plot(results['time'], results['body_velocity'], label='Body', linewidth=2)
            ax2.set_ylabel('Velocity (m/s)')
            ax2.legend()
            ax2.grid(True, alpha=0.3)
            ax2.set_title('Velocity Response')

            ax3.plot(results['time'], results['wheel_acceleration'], label='Wheel', linewidth=2)
            ax3.plot(results['time'], results['body_acceleration'], label='Body', linewidth=2)
            ax3.set_xlabel('Time (s)')
            ax3.set_ylabel('Acceleration (m/s²)')
            ax3.legend()
            ax3.grid(True, alpha=0.3)
            ax3.set_title('Acceleration Response')

            ax4.plot(results['time'], results['road_input'], 'r-', linewidth=2)
            ax4.set_xlabel('Time (s)')
            ax4.set_ylabel('Road Displacement (m)')
            ax4.grid(True, alpha=0.3)
            ax4.set_title('Road Input Profile')

            plt.tight_layout()
            st.pyplot(fig)

        with col2:
            st.subheader("System Metrics")

            # Calculate metrics
            rms_wheel = np.sqrt(np.mean(results['wheel_acceleration']**2))
            rms_body = np.sqrt(np.mean(results['body_acceleration']**2))

            # Display metrics
            st.metric("RMS Wheel Acceleration", f"{rms_wheel:.2f} m/s²")
            st.metric("RMS Body Acceleration", f"{rms_body:.2f} m/s²")

            # System info
            st.subheader("System Information")
            omega1, omega2 = model.calculate_natural_frequencies()
            f1, f2 = omega1/(2*np.pi), omega2/(2*np.pi)

            st.write(f"Natural Frequency 1: {f1:.2f} Hz")
            st.write(f"Natural Frequency 2: {f2:.2f} Hz")

            zeta1, zeta2 = model.calculate_damping_ratios()
            st.write(f"Damping Ratio 1: {zeta1:.3f}")
            st.write(f"Damping Ratio 2: {zeta2:.3f}")

with tab2:
    st.header("Vibration Analysis")

    # Run analysis
    if st.button("Analyze Vibrations", type="primary"):
        with st.spinner("Analyzing vibrations..."):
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

        # Display results
        col1, col2 = st.columns([2, 1])

        with col1:
            st.subheader("Frequency Spectrum")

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
            st.pyplot(fig)

        with col2:
            st.subheader("Risk Assessment")

            # Risk score gauge
            if risk_score < 3:
                st.success(f"Low Risk: {risk_score:.1f}/10")
            elif risk_score < 6:
                st.warning(f"Moderate Risk: {risk_score:.1f}/10")
            elif risk_score < 8:
                st.error(f"High Risk: {risk_score:.1f}/10")
            else:
                st.error(f"Very High Risk: {risk_score:.1f}/10")

            st.subheader("Key Factors")
            st.write(f"RMS Body Acc: {risk_factors['rms_body_acc']:.2f} m/s²")
            st.write(f"Dominant Freq: {risk_factors['dominant_freq_body']:.1f} Hz")
            st.write(f"Crest Factor: {risk_factors['crest_body']:.2f}")

            # Download reports section
            st.subheader("📄 Download Reports")

            # Prepare data for reports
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

            # PDF Download
            pdf_buffer = generate_pdf_report(analysis_results, system_params, simulation_params, fig)
            st.download_button(
                label="📕 Download PDF Report",
                data=pdf_buffer,
                file_name="vibration_analysis_report.pdf",
                mime="application/pdf",
                help="Download comprehensive vibration analysis report in PDF format"
            )

            # Word Download
            word_buffer = generate_word_report(analysis_results, system_params, simulation_params, fig)
            st.download_button(
                label="📝 Download Word Report",
                data=word_buffer,
                file_name="vibration_analysis_report.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                help="Download comprehensive vibration analysis report in Word format"
            )

            # JSON Data Export for Future Analysis
            import json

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
            st.download_button(
                label="💾 Download Analysis Data (JSON)",
                data=json_data,
                file_name=f"vibration_analysis_data_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                help="Download complete analysis data in JSON format for future analysis and comparison"
            )

with tab3:
    st.header("Predictive Maintenance")

    # Run maintenance analysis
    if st.button("Check Maintenance Status", type="primary"):
        with st.spinner("Analyzing maintenance needs..."):
            t_span = np.linspace(0, 10, 1000)
            results = simulator.simulate_response(t_span, speed_ms, load_factor, road_roughness)

            recommendations = predictor.predict_maintenance_schedule(results)

        # Display recommendations
        st.subheader("Maintenance Recommendations")

        for component, data in recommendations.items():
            if component == 'general_inspection':
                if data['recommended']:
                    st.warning(f"⚠️ {data['reason']}")
                continue

            with st.expander(f"{component.replace('_', ' ').title()}", expanded=True):
                prob = data['probability']
                urgency = data['urgency']
                days = data['estimated_days']

                col1, col2, col3 = st.columns(3)

                with col1:
                    if prob > 0.7:
                        st.error(f"High Risk: {prob:.1%}")
                    elif prob > 0.4:
                        st.warning(f"Medium Risk: {prob:.1%}")
                    else:
                        st.success(f"Low Risk: {prob:.1%}")

                with col2:
                    if urgency == 'high':
                        st.error(f"Urgency: {urgency.upper()}")
                    elif urgency == 'medium':
                        st.warning(f"Urgency: {urgency.upper()}")
                    else:
                        st.info(f"Urgency: {urgency.upper()}")

                with col3:
                    if days:
                        st.info(f"Service within: {days} days")

        # Detailed report
        st.subheader("Detailed Report")
        report = predictor.generate_maintenance_report(recommendations)
        st.code(report, language="text")

with tab4:
    st.header("Parametric Study")

    # Parametric study controls
    study_param = st.selectbox("Parameter to Study", ["Suspension Damping", "Suspension Stiffness", "Load Factor"])
    param_values = st.slider("Parameter Range", 0.5, 2.0, (0.8, 1.5), 0.1)

    if st.button("Run Parametric Study", type="primary"):
        with st.spinner("Running parametric study..."):
            t_span = np.linspace(0, 10, 1000)

            # Generate parameter values
            if study_param == "Suspension Damping":
                params = np.linspace(param_values[0] * c2, param_values[1] * c2, 10)
                param_name = "Damping (Ns/m)"
            elif study_param == "Suspension Stiffness":
                params = np.linspace(param_values[0] * k2, param_values[1] * k2, 10)
                param_name = "Stiffness (N/m)"
            else:  # Load Factor
                params = np.linspace(param_values[0], param_values[1], 10)
                param_name = "Load Factor"

            rms_body_acc = []
            risk_scores = []

            for param_val in params:
                if study_param == "Suspension Damping":
                    model_temp = SuspensionModel(m1, m2, k1, k2, c1, param_val)
                elif study_param == "Suspension Stiffness":
                    model_temp = SuspensionModel(m1, m2, k1, param_val, c1, c2)
                else:
                    model_temp = SuspensionModel(m1, m2 * param_val, k1, k2, c1, c2)

                sim_temp = SuspensionSimulator(model_temp)
                results = sim_temp.simulate_response(t_span, speed_ms, 1.0, road_roughness)

                rms_acc = np.sqrt(np.mean(results['body_acceleration']**2))
                rms_body_acc.append(rms_acc)

                risk_score, _ = analyzer.analyze_vibration_risk(
                    results['body_acceleration'],
                    results['wheel_acceleration'],
                    speed_ms
                )
                risk_scores.append(risk_score)

        # Plot results
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

        ax1.plot(params, rms_body_acc, 'bo-', linewidth=2, markersize=8)
        ax1.set_xlabel(param_name)
        ax1.set_ylabel('RMS Body Acceleration (m/s²)')
        ax1.set_title(f'Effect of {study_param} on Acceleration')
        ax1.grid(True, alpha=0.3)

        ax2.plot(params, risk_scores, 'ro-', linewidth=2, markersize=8)
        ax2.set_xlabel(param_name)
        ax2.set_ylabel('Vibration Risk Score')
        ax2.set_title(f'Effect of {study_param} on Risk')
        ax2.grid(True, alpha=0.3)

        plt.tight_layout()
        st.pyplot(fig)

# Footer
st.markdown("---")
st.markdown("Built with Streamlit | Motorcycle Suspension Analysis Tool")
