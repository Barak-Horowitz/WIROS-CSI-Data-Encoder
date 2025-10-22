import _Const as CONST
import numpy as np
# Class contains functions that return likelyhood of matching AoA or ToF given input data and value
class CSI_Calculations:
    """
    Computes the AoA response magnitude for a given angle (no ToF term).
    csi: complex CSI matrix of shape (n_ant, n_subcarriers)
    angle: candidate AoA in radians
    """
    def calculate_AoA_magnitude(self, csi, angle):

        n_ant, n_sub = csi.shape
        antenna_idx = np.arange(n_ant)[:, np.newaxis]           # (n_ant, 1)
        subcarrier_idx = np.arange(n_sub)[np.newaxis, :]        # (1, n_sub)

        # frequency and wavelength per subcarrier
        frequencies = CONST.base_frequency + (subcarrier_idx - n_sub // 2) * CONST.spacing_between_subcarriers
        wavelengths = CONST.speed_of_light / frequencies

        # AoA steering across antennas
        steering_AoA = np.exp(
            1j * 2 * np.pi * antenna_idx * CONST.dist_between_antennas_meters * np.sin(angle) / wavelengths
        )

        # Multiply element-wise (across antennas and subcarriers) and sum
        total_magnitude = np.abs(np.sum(csi * steering_AoA))

        return total_magnitude
    
    """
    Smooth each AoA power spectrum with a 5-tap kernel and pick the max.
    magnitude_samples: (T, A)
    theta_values: (A,)
    Returns: (raw_track, smooth_track)
    """
    def aoa_track_simple_conv(self, magnitude_samples, theta_values):
        # 5-element symmetric kernel (heavier center)
        kernel = np.array([0.1, 0.2, 0.4, 0.2, 0.1], dtype=float)
        kernel /= kernel.sum()

        T, A = magnitude_samples.shape
        track = np.zeros(T)
        prev = None
        alpha = 0.2  # temporal smoothing

        for t in range(T):
            P = magnitude_samples[t]
            m = np.max(P)
            if m > 0:
                P = P / m

            # convolve along the angle axis
            smoothed = np.convolve(P, kernel, mode="same")

            # pick the max index of the smoothed spectrum
            k = np.argmax(smoothed)
            th = theta_values[k]

            # simple temporal exponential moving average (EMA)
            if prev is None:
                prev = th
            else:
                delta = np.angle(np.exp(1j * (th - prev)))  # circular difference
                prev = prev + alpha * delta

            track[t] = prev

        return track
        
    