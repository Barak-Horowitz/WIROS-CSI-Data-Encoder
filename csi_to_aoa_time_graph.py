import _Const as CONST
from csi_data_fetcher import csi_data_fetcher
from csi_calculations import CSI_Calculations
import numpy as np
import matplotlib.pyplot as plt
if __name__ == "__main__":
    print("CREATING A CSI TO AOA TIME GRAPH")
    data_fetcher = csi_data_fetcher(CONST.DYNAMODB_TABLE_NAME, CONST.S3_BUCKET_NAME, CONST.REGION_NAME)
    data_calculator = CSI_Calculations()
    dataset = data_fetcher.get_csi_matrix(CONST.device_name, CONST.beginning_timestamp, CONST.end_timestamp)
    print("successfully fetched data")
    theta_values = np.arange(CONST.min_angle_radians, CONST.max_angle_radians, CONST.scan_rate_radians)
    magnitude_samples = np.zeros((dataset.shape[0], len(theta_values)))
    print("calculating magnitudes")
    for  i, datapoint in enumerate(dataset):
        # average out over transmitters
        datapoint_rx = np.mean(datapoint, axis=0)
        
        #calculate magnitudes
        AoA_magnitudes = np.zeros(len(theta_values))
        for j, theta in enumerate(theta_values):
            AoA_magnitudes[j] = data_calculator.calculate_AoA_magnitude(datapoint_rx, theta)
            
        #normalize magnitudes
        max_val = np.max(AoA_magnitudes)
        AoA_magnitudes /= max_val
        magnitude_samples[i] = AoA_magnitudes

    # smooth individual datapoints    
    track = data_calculator.aoa_track_simple_conv(magnitude_samples, theta_values)
    
    
    # smooth across packets 
    kernel = np.hanning(210)
    kernel /= kernel.sum()
    track = np.convolve(track, kernel, mode="same")
    plt.figure(figsize=(10, 4))
    plt.plot(np.arange(len(track)), track, color='tab:blue', lw=2)
    plt.xlabel("Packet index")
    plt.ylabel("AoA (rads)")
    plt.title("Smoothed AoA Over Time")
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.show()  
    
