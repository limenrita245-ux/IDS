import numpy as np
from scipy import integrate

class SuspensionModel:
    """
    2DOF Motorcycle Suspension Model

    Represents the motorcycle suspension as a two-degree-of-freedom system:
    - DOF 1: Wheel (unsprung mass)
    - DOF 2: Body (sprung mass - rider + motorcycle)

    System equations:
    m1 * x1'' + c1*(x1' - r') + c2*(x1' - x2') + k1*(x1 - r) + k2*(x1 - x2) = 0
    m2 * x2'' + c2*(x2' - x1') + k2*(x2 - x1) = 0

    Where:
    - x1: wheel displacement
    - x2: body displacement
    - r: road input displacement
    """

    def __init__(self, m1=50, m2=200, k1=25000, k2=50000, c1=1500, c2=2500):
        """
        Initialize suspension model parameters.

        Parameters:
        m1: unsprung mass (wheel) [kg]
        m2: sprung mass (body) [kg]
        k1: tire stiffness [N/m]
        k2: suspension spring stiffness [N/m]
        c1: tire damping [Ns/m]
        c2: suspension damping [Ns/m]
        """
        self.m1 = m1
        self.m2 = m2
        self.k1 = k1
        self.k2 = k2
        self.c1 = c1
        self.c2 = c2

        # Derived parameters
        self.M = np.array([[m1, 0], [0, m2]])  # Mass matrix
        self.K = np.array([[k1 + k2, -k2], [-k2, k2]])  # Stiffness matrix
        self.C = np.array([[c1 + c2, -c2], [-c2, c2]])  # Damping matrix

    def system_equations(self, t, y, road_input_func):
        """
        System of ODEs for the 2DOF suspension.

        Parameters:
        t: time
        y: state vector [x1, x1', x2, x2']
        road_input_func: function that returns road displacement at time t

        Returns:
        dy/dt
        """
        x1, v1, x2, v2 = y

        # Road input and its derivative (assuming constant velocity for simplicity)
        r = road_input_func(t)
        r_dot = 0  # For now, assume road velocity is zero (static road)

        # Equations of motion
        # m1 * v1' = -c1*(v1 - r_dot) - c2*(v1 - v2) - k1*(x1 - r) - k2*(x1 - x2)
        # m2 * v2' = -c2*(v2 - v1) - k2*(x2 - x1)

        a1 = (-self.c1*(v1 - r_dot) - self.c2*(v1 - v2) -
              self.k1*(x1 - r) - self.k2*(x1 - x2)) / self.m1

        a2 = (-self.c2*(v2 - v1) - self.k2*(x2 - x1)) / self.m2

        return [v1, a1, v2, a2]

    def simulate(self, t_span, y0=None, road_input=None):
        """
        Simulate the suspension response.

        Parameters:
        t_span: time array
        y0: initial conditions [x1_0, v1_0, x2_0, v2_0]
        road_input: road displacement array (same length as t_span)

        Returns:
        solution array
        """
        if y0 is None:
            y0 = [0, 0, 0, 0]  # Start from rest

        if road_input is None:
            road_input = np.zeros_like(t_span)

        # Create interpolation function for road input
        from scipy import interpolate
        road_func = interpolate.interp1d(t_span, road_input,
                                       kind='linear', bounds_error=False,
                                       fill_value=0)

        # Solve ODE
        sol = integrate.solve_ivp(
            lambda t, y: self.system_equations(t, y, road_func),
            [t_span[0], t_span[-1]],
            y0,
            t_eval=t_span,
            method='RK45',
            rtol=1e-8
        )

        return sol.y.T  # Transpose to get [time, states]

    def calculate_natural_frequencies(self):
        """
        Calculate natural frequencies of the system.

        Returns:
        omega1, omega2: natural frequencies (rad/s)
        """
        # Eigenvalue problem: det(K - omega^2 M) = 0
        # Solve generalized eigenvalue problem
        eigenvals, _ = np.linalg.eig(np.linalg.inv(self.M) @ self.K)

        # Natural frequencies (take positive real parts)
        omegas = np.sqrt(np.real(eigenvals))
        omegas = np.sort(omegas)

        return omegas[0], omegas[1]

    def calculate_mode_shapes(self):
        """
        Calculate mode shapes (eigenvectors) of the system.

        Returns:
        mode1, mode2: normalized mode shapes
        """
        eigenvals, eigenvectors = np.linalg.eig(np.linalg.inv(self.M) @ self.K)

        # Sort by eigenvalue
        idx = np.argsort(eigenvals)
        eigenvals = eigenvals[idx]
        eigenvectors = eigenvectors[:, idx]

        # Normalize mode shapes (make first component positive)
        mode1 = eigenvectors[:, 0]
        mode2 = eigenvectors[:, 1]

        if mode1[0] < 0:
            mode1 = -mode1
        if mode2[0] < 0:
            mode2 = -mode2

        return mode1, mode2

    def calculate_damping_ratios(self):
        """
        Calculate damping ratios for each mode.

        Returns:
        zeta1, zeta2: damping ratios
        """
        # For each mode: zeta = (phi^T C phi) / (2 * omega * phi^T M phi)
        mode1, mode2 = self.calculate_mode_shapes()
        omega1, omega2 = self.calculate_natural_frequencies()

        # Modal damping for mode 1
        modal_mass1 = mode1.T @ self.M @ mode1
        modal_stiffness1 = mode1.T @ self.K @ mode1
        modal_damping1 = mode1.T @ self.C @ mode1

        zeta1 = modal_damping1 / (2 * np.sqrt(modal_mass1 * modal_stiffness1))

        # Modal damping for mode 2
        modal_mass2 = mode2.T @ self.M @ mode2
        modal_stiffness2 = mode2.T @ self.K @ mode2
        modal_damping2 = mode2.T @ self.C @ mode2

        zeta2 = modal_damping2 / (2 * np.sqrt(modal_mass2 * modal_stiffness2))

        return zeta1, zeta2

    def get_system_info(self):
        """
        Get comprehensive system information.

        Returns:
        dict with system parameters and derived quantities
        """
        omega1, omega2 = self.calculate_natural_frequencies()
        f1, f2 = omega1/(2*np.pi), omega2/(2*np.pi)
        zeta1, zeta2 = self.calculate_damping_ratios()
        mode1, mode2 = self.calculate_mode_shapes()

        info = {
            'parameters': {
                'm1': self.m1, 'm2': self.m2,
                'k1': self.k1, 'k2': self.k2,
                'c1': self.c1, 'c2': self.c2
            },
            'natural_frequencies': {'omega1': omega1, 'omega2': omega2, 'f1': f1, 'f2': f2},
            'damping_ratios': {'zeta1': zeta1, 'zeta2': zeta2},
            'mode_shapes': {'mode1': mode1, 'mode2': mode2}
        }

        return info
