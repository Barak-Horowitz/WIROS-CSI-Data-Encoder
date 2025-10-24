import boto3
from boto3.dynamodb.conditions import Key
import numpy as np
from typing import Tuple, List
from pydantic import BaseModel
import _Const as CONST

class CSI_Metadata(BaseModel):
    mac_address: str
    timestamp: float
    device_name: str
    offset_in_file: int
    message_size: int
    message_id: int
    access_point: int
    channel_number: int
    matrix_rows: int
    matrix_columns: int
    bandwidth: int
    spatial_channels: int
    rssi: int
    fc: int
    sequence_number: int
    location_on_s3_server: str

class csi_data_fetcher:    
    def __init__(self, dynamodb_table : str, s3_bucket: str, region_name: str):
        self.dynamodb = boto3.resource("dynamodb", region_name=region_name)
        self.table = self.dynamodb.Table(dynamodb_table)
        self.s3 = boto3.client("s3", region_name=region_name)
        self.s3_bucket = s3_bucket
        
    def query_metadata(self, device_name : str, start_time : int, end_time : int):
        # Query DynamoDB for metadata entries within timestamp range matching mac address
        response = self.table.query(
            KeyConditionExpression=Key("device_name").eq(device_name)
                           & Key("timestamp").between(start_time, end_time)
        )
        
        items = response.get("Items", [])
        metadata =  [CSI_Metadata(**item) for item in items]
        # Sort chronologically before returning
        metadata.sort(key=lambda x: x.timestamp)
        return metadata
    
    def fetch_csi_file(self, location: str) -> bytes:
        resp = self.s3.get_object(
            Bucket = self.s3_bucket,
            Key=location,        
        )
        return resp["Body"].read()
    
    
    
    # data is stored as all real values followed by all imag values
    def parse_csi_message(self, data: bytes, rows: int, cols: int, subcarriers : int) -> np.ndarray:
        floats = np.frombuffer(data, dtype=np.float32)
        real = floats[:len(floats) // 2].reshape((rows, cols, subcarriers))
        imag = floats[len(floats) // 2:].reshape((rows, cols, subcarriers))
        return real + 1j * imag
        
    
    def get_csi_matrix(self, device_name : str, start_time : int, end_time : int) -> np.ndarray:
        
        metadata_entries = self.query_metadata(device_name, start_time, end_time)
        if not metadata_entries:
            raise ValueError(f"No CSI data found for given time range{start_time} to {end_time} and DEVICE NAME {device_name}.")
        print("grabbed metadata entries")
        matrices = []
        file_dict = {}
        matrix_rows = metadata_entries[0].matrix_rows
        matrix_columns = metadata_entries[0].matrix_columns
        # grab all files and offsets
        for meta in metadata_entries:
            if meta.matrix_rows != matrix_rows or meta.matrix_columns != matrix_columns:
                raise ValueError("Not all datapoints have same amount of columns and rows - ending in error")
            
            if meta.location_on_s3_server not in file_dict:
                file_dict[meta.location_on_s3_server] = [(meta.offset_in_file, meta.message_size)]
            else:
                file_dict[meta.location_on_s3_server].append((meta.offset_in_file, meta.message_size))
        
        # for every file in file dict, load it onto a memory buffer and then grab all the data we need
        for file_location in file_dict.keys():
            print(f"grabbing csi file {file_location}")
            buffer = self.fetch_csi_file(file_location)
            for offset, size in file_dict[file_location]:
                raw = buffer[offset : offset + size]
                mat = self.parse_csi_message(raw, matrix_rows, matrix_columns, CONST.number_of_subcarriers)    
                matrices.append(mat)     
        
        return np.stack(matrices, axis=0)
