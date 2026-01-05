# 🏍️ Motorcycle Suspension Vibration Analysis Tool

A comprehensive Python-based tool for analyzing motorcycle suspension vibrations, predicting maintenance needs, and optimizing rider comfort and safety.

## 🎯 Problem Statement

Poor road conditions cause excessive vibrations in motorcycles, leading to:
- **Rider discomfort and fatigue**
- **Reduced control and safety risks**
- **Accelerated wear and damage to components**
- **Higher maintenance costs**

This project addresses these issues through mathematical modeling, simulation, and predictive analytics.

## 🔧 Solution Overview

The tool models motorcycle suspension as a **two-degree-of-freedom (2DOF) system** and provides:

- **Mathematical modeling** of suspension dynamics using ODEs
- **Vibration analysis** in time and frequency domains
- **Predictive maintenance** recommendations
- **Interactive dashboard** for parameter exploration
- **Risk assessment** for different riding conditions

## 📐 Mathematical Foundation

### System Model
The motorcycle suspension is modeled as a 2DOF system:
- **DOF 1**: Wheel (unsprung mass, m₁)
- **DOF 2**: Body (sprung mass, m₂ - rider + motorcycle)

### Equations of Motion
```
m₁ * ẍ₁ + c₁*(ẋ₁ - ṙ) + c₂*(ẋ₁ - ẋ₂) + k₁*(x₁ - r) + k₂*(x₁ - x₂) = 0
m₂ * ẍ₂ + c₂*(ẋ₂ - ẋ₁) + k₂*(x₂ - x₁) = 0
```

Where:
- `x₁, x₂`: Displacements of wheel and body
- `r`: Road input displacement
- `k₁, k₂`: Stiffness coefficients
- `c₁, c₂`: Damping coefficients

### Analysis Techniques
- **Modal Analysis**: Natural frequencies and mode shapes
- **FFT Analysis**: Frequency domain vibration analysis
- **Risk Scoring**: Vibration risk assessment based on RMS, crest factor, and frequency content

## ✨ Features

### 🧮 Core Functionality
- **2DOF Suspension Modeling**: Accurate representation of motorcycle dynamics
- **Road Profile Simulation**: Random road input generation
- **Time Domain Analysis**: Displacement, velocity, and acceleration responses
- **Frequency Domain Analysis**: FFT-based vibration spectrum analysis
- **Modal Analysis**: Natural frequencies and damping ratios

### 📊 Interactive Dashboard
- **Parameter Adjustment**: Real-time tuning of suspension parameters
- **Simulation Results**: Visual plots of system responses
- **Vibration Risk Calculator**: Safety assessment for different conditions
- **Maintenance Predictions**: Component failure probability estimates

### 🔍 Advanced Analysis
- **Parametric Studies**: Effect of parameters on performance
- **Resonance Detection**: Identification of dangerous vibration frequencies
- **Maintenance Scheduling**: Predictive recommendations based on vibration patterns

## 🛠️ Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Steps
1. **Clone or download** the project files
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   streamlit run app.py
   ```

4. **Open your browser** to the displayed local URL (typically http://localhost:8501)

## 📖 Usage

### Interactive Dashboard
The Streamlit app provides four main tabs:

#### 1. 📊 Simulation Results
- Adjust suspension parameters in the sidebar
- Click "Run Simulation" to see time-domain responses
- View system metrics and natural frequencies

#### 2. 🔍 Vibration Analysis
- Analyze frequency spectra of body and wheel accelerations
- View vibration risk scores and key factors
- Identify dominant vibration frequencies

#### 3. 🔧 Maintenance
- Get predictive maintenance recommendations
- View failure probabilities for suspension components
- Access detailed maintenance reports

#### 4. 📈 Parametric Study
- Study effects of damping, stiffness, or load on performance
- Visualize parameter sensitivity
- Optimize suspension design

### Jupyter Notebook
For detailed analysis and custom studies:
```bash
jupyter notebook notebook.ipynb
```

The notebook includes:
- Step-by-step mathematical modeling
- Interactive parameter exploration
- Advanced visualization examples
- Parametric study demonstrations

## 📊 Sample Results

### Typical System Parameters
- **Wheel Mass**: 50 kg
- **Body Mass**: 200 kg
- **Tire Stiffness**: 25,000 N/m
- **Suspension Stiffness**: 50,000 N/m
- **Natural Frequencies**: ~2.5 Hz and ~8.5 Hz

### Performance Metrics
- **RMS Acceleration**: < 2.0 m/s² (comfortable)
- **Vibration Risk Score**: < 5/10 (acceptable)
- **Maintenance Interval**: 90-180 days (normal conditions)

## 🎯 Applications

### For Engineers
- **Suspension Design**: Optimize parameters for specific motorcycles
- **Component Selection**: Choose appropriate springs and dampers
- **Performance Tuning**: Balance comfort vs. handling

### For Riders
- **Maintenance Planning**: Schedule service based on actual usage
- **Safety Assessment**: Evaluate vibration risks for different roads
- **Parameter Tuning**: Understand effects of load and speed

### For Manufacturers
- **Quality Control**: Validate suspension performance
- **Design Validation**: Test virtual prototypes
- **Customer Support**: Provide data-driven recommendations

## 📚 Technical Details

### Libraries Used
- **NumPy**: Numerical computations and array operations
- **SciPy**: ODE solving and signal processing
- **Matplotlib**: Data visualization and plotting
- **Streamlit**: Interactive web dashboard
- **Jupyter**: Notebook-based analysis environment

### File Structure
```
motorcycle-suspension-analysis/
├── app.py                    # Streamlit dashboard
├── suspension_model.py       # 2DOF system model
├── simulation.py            # Simulation engine
├── analysis.py              # Vibration analysis tools
├── predictive_maintenance.py # Maintenance prediction
├── notebook.ipynb           # Jupyter analysis notebook
├── requirements.txt         # Python dependencies
├── README.md                # This file
└── TODO.md                  # Project task list
```

## 🔬 Validation

The mathematical model has been validated against:
- Known physics principles for 2DOF systems
- Typical motorcycle suspension parameters
- Published vibration analysis literature
- Industry standards for vibration comfort

## 🚀 Future Enhancements

- **3DOF Model**: Include pitch degree of freedom
- **Nonlinear Elements**: Progressive springs and dampers
- **Real-time Data**: Integration with sensors
- **Machine Learning**: Advanced failure prediction
- **Multi-body Dynamics**: Full motorcycle modeling

## 📄 License

This project is open-source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to:
- Report bugs or issues
- Suggest new features
- Submit pull requests
- Improve documentation

## 📞 Support

For questions or support:
- Check the Jupyter notebook for detailed examples
- Review the code documentation and comments
- Open an issue on the project repository

---

**Built with ❤️ for safer, more comfortable motorcycle riding**
