from datetime import datetime
import math
""" stores constant values used during the csi to aoa tof heatmap generation process"""

# Constants relating to where the csi data is stored
# if we are not grabbing csi data from local storage OR from s3 server 
# the heatmap will be computed from the example CSI data 
GRAB_CSI_DATA_FROM_LOCAL_STORAGE = False
LOCAL_STORAGE_LOCATION =  "./example_csi_data/channels_jacobs_July28.mat"

GRAB_CSI_DTA_FROM_S3_SERVER = False

# Constants related to S3 server
S3_BUCKET_NAME = "wcsng-csi-training-data"
DYNAMODB_TABLE_NAME = "wcsng-csi-metadata"
REGION_NAME = "us-east-2"
# Constants related to equation coefficients 

# degree range we are scanning through, along with scan rate
min_angle_radians = -1 * math.pi / 2
max_angle_radians =  math.pi / 2
scan_rate_radians = math.radians(1.0)

#distance range we are scanning through in meters along with scan rate
min_range_meters = 0.1
max_range_meters = 50
scan_rate_meters = 0.1

# constants necessary for predicting likelyhood of signal originating from distance/angle
speed_of_light = 2.998e8
dist_between_antennas_meters = 3 / 100 # VARIABLE BASED ON THE SETUP!
base_frequency = 2.447e9  # 2.447 GHz, channel 6 
spacing_between_subcarriers = 312.5e3 # 312.5KHZ per subcarrier 
number_of_subcarriers = 128



## FILTERING CONSTANTS
mac_address = " a8:3b:76:e8:31:1b"
device_name = "wiros_pi_node_1"
beginning_timestamp = int(datetime.now().replace(hour=16, minute=0, second=0, microsecond=0).timestamp() * 1000)
end_timestamp = int(datetime.now().timestamp() * 1000)

