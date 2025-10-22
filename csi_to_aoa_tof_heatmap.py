import _Const as CONST
from scipy.io import loadmat
import h5py
import numpy as np
import matplotlib.pyplot as plt
class csi_to_aoa_tof_heatmap_converter:
    
    """ helper function, given a channel number returns the wavelength of the channel"""
    def calculate_wavelength(self, channel):
        if 1 <= channel <= 14: #2.4Ghz band
            channel_frequency = (2412e6 + 5e6 * (channel - 1))
        else:
            channel_frequency = (5000e6 + 5e6 * channel)
        return CONST.speed_of_light / channel_frequency
    
    """ 
    helper function, when called returns a 4D matrix 
    channels [datapoints, frequency, n_ant, n_ap] where
    datapoints is the CSI data values, frequency is the 
    number of subcarriers in the CSI measurement, n_ant is the 
    antenna number the CSI data was calculated from, and n_AP is the 
    wifi AP the csi data was calculated from
    """
    def load_in_from_DLOC_dataset(self):
        with h5py.File(CONST.LOCAL_STORAGE_LOCATION, 'r') as f:
            dataset = f['channels'][:] # [:] required for conversion to tensor
            return dataset
        
    
    def compute_ToF_AoA_pairing_magnitude(self, csi, angle, distance):
        n_ant, n_sub = csi.shape
        
        antenna_idx = np.arange(n_ant)[:, np.newaxis] # (n_ant, 1)
        subchannel_idx = np.arange(n_sub)[np.newaxis, :] #(1, n_ant)
        
        # compute wavelength/channel
        frequencies = CONST.base_frequency + (subchannel_idx - n_sub // 2) * CONST.spacing_between_subcarriers
        wavelengths =  CONST.speed_of_light / frequencies
        
        steering_AoA = np.exp(1j * 2 * np.pi * antenna_idx * CONST.dist_between_antennas_meters * np.sin(angle) / wavelengths)
        
        steering_ToF = np.exp(1j * 2 * np.pi * subchannel_idx * CONST.spacing_between_subcarriers * distance / CONST.speed_of_light)
        
        # Multiply element-wise and sum over both dimensions
        total_magnitude = np.abs(np.sum(csi * steering_AoA * steering_ToF))
        
        return total_magnitude

    def compute_wavelength_from_frequency(self, frequency):
        return CONST.speed_of_light / frequency 
    
        
            
if __name__ == "__main__":
    print("RUNNING HEATMAP CONVERTER")
    obj = csi_to_aoa_tof_heatmap_converter()
    # DATASET PARAMS - [AP_NUM, ANTENNA_NUM, SUBCARRIER, DATAPOINT]
    dataset = obj.load_in_from_DLOC_dataset()
    print(dataset.shape) #(4,4,234,11440)
    for ap_idx in range(1): # SWAP WITH DATASET.SHAPE[0] WHEN CALCULATING FOR ALL AP's
        csi_data = dataset[ap_idx, :, :, :] # grab all CSI datapoints relating to current ap#
        csi_data = csi_data['real'] + 1j * csi_data['imag'] # convert structured array into complex values
         # csi_matrix = np.mean(csi_data, axis=-1) 
        csi_matrix = csi_data[:,:, 0] # grab just one datapoint # - TURN THIS INTO A FOR LOOP EVENTUALLY
              
        theta_values = np.arange(CONST.min_angle_radians, CONST.max_angle_radians, CONST.scan_rate_radians)
        distance_values = np.arange(CONST.min_range_meters, CONST.max_range_meters, CONST.scan_rate_meters)
        polar_coordinates = np.zeros((len(theta_values), len(distance_values)))
        
        # loop over (angle, distance) pairings calculating magnitudes for each one 
        for i, theta in enumerate(theta_values):
            for j, dist in enumerate(distance_values):
                polar_coordinates[(i, j)]  = obj.compute_ToF_AoA_pairing_magnitude(csi_matrix, theta, dist)
        
        # shift cartesian coordinates so we get full scope of values
        shift = np.array([-25])
        theta_grid, dist_grid = np.meshgrid(theta_values, distance_values, indexing='ij')
        x = dist_grid * np.cos(theta_grid) - shift
        y = dist_grid * np.sin(theta_grid) - shift
        cartesian_points = np.stack([x.ravel(), y.ravel(), polar_coordinates.ravel()], axis=-1)


        
                
                
            
        # plot heatmap
        plt.imshow(polar_coordinates, 
           extent=[theta_values[0], theta_values[-1], distance_values[0], distance_values[-1]],
           origin='lower',
           aspect='auto',
           cmap='hot')

        plt.xlabel('Distance (m) along x axis')
        plt.ylabel('Distance (m) along y axis')
        plt.title('AoA-ToF location estimation Heatmap')
        plt.colorbar(label='Normalized magnitude')
        plt.show()
        


    
            
                
                
    