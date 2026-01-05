import numpy as np
from suspension_model import SuspensionModel

class SuspensionSimulator:
    """
    Simulator for motorcycle suspension under various road conditions.
    """

    def __init__(self, model=None):
        self.model = model if model else SuspensionModel()

    def generate_road_profile(self, t, roughness=0.01, speed=20):
        """
        Generate a random road profile using white noise.

        Parameters:
        t: time array
        roughness: amplitude of road irregularities (m)
        speed: vehicle speed (m/s)

        Returns:
        road displacement array
        """
        # Convert speed to spatial frequency
        dt = t[1] - t[0] if len(t) > 1 else 0.01
        spatial_freq = speed / dt

        # Generate white noise and filter for realistic road profile
        np.random.seed(42)  # for reproducibility
        noise = np.random.normal(0, roughness, len(t))

        # Simple low-pass filter to simulate road correlation
        road_profile = np.convolve(noise, np.ones(10)/10, mode='same')

        return road_profile

    def simulate_response(self, t_span, speed=20, load_factor=1.0, road_roughness=0.01):
        """
        Simulate suspension response to road input.

        Parameters:
        t_span: time array
        speed: vehicle speed (m/s)
        load_factor: multiplier for body mass (rider + cargo)
        road_roughness: amplitude of road irregularities

        Returns:
        dict with time, displacements, velocities, accelerations
        """
        # Adjust model for load
        adjusted_model = SuspensionModel(
            m2=self.model.m2 * load_factor,
            k1=self.model.k1, k2=self.model.k2,
            c1=self.model.c1, c2=self.model.c2
        )

        # Generate road input
        road_input = self.generate_road_profile(t_span, road_roughness, speed)

        # Simulate
        sol = adjusted_model.simulate(t_span, road_input=road_input)

        # Extract results
        results = {
            'time': t_span,
            'wheel_displacement': sol[:, 0],
            'wheel_velocity': sol[:, 1],
            'body_displacement': sol[:, 2],
            'body_velocity': sol[:, 3],
            'road_input': road_input
        }

        # Calculate accelerations
        dt = t_span[1] - t_span[0]
        results['wheel_acceleration'] = np.gradient(results['wheel_velocity'], dt)
        results['body_acceleration'] = np.gradient(results['body_velocity'], dt)

        return results

    def parametric_study(self, param_ranges, base_params=None):
        """
        Perform parametric study by varying suspension parameters.

        Parameters:
        param_ranges: dict with parameter names and value ranges
        base_params: dict with base parameter values

        Returns:
        dict with results for each parameter combination
        """
        if base_params is None:
            base_params = {
                'speed': 20,
                'load_factor': 1.0,
                'road_roughness': 0.01
            }

        results = {}

        for param, values in param_ranges.items():
            param_results = []
            for val in values:
                params = base_params.copy()
                params[param] = val

                t_span = np.linspace(0, 10, 1000)
                sim_result = self.simulate_response(t_span, **params)
                param_results.append(sim_result)

            results[param] = param_results

        return results
