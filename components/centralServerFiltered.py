from components.centralServer import CentralServer
import numpy as np
import time
# from sklearn.cluster import DBSCAN

class CentralServerFiltered(CentralServer):
    def __init__(self, configParser):
        super().__init__(configParser)
    
    async def aggregate_data(self) -> None:
        async with self.received_data_lock:
            for region_id, data in self.received_data.items():
                # If no data has been received, skip aggregation
                if len(data) == 0:
                    continue
                
                data_array = np.array(data)

                # Calculate mean and median for each column
                means = np.mean(data_array, axis=0)
                medians = np.median(data_array, axis=0)

                # Calculate bounds for each column
                lower_bounds = medians - 0.3 * means
                upper_bounds = medians + 0.3 * means

                # Create a boolean mask for rows where ALL columns are within bounds
                mask = np.all((data_array >= lower_bounds) & (data_array <= upper_bounds), axis=1)

                # Apply mask: keep only rows that pass the filter for all columns at once
                filtered_data = data_array[mask]

                # If no rows pass the filter, fall back to original data
                if filtered_data.shape[0] == 0:
                    filtered_data = data_array
                
                # Calculate the mean of the filtered data
                mean_data = np.mean(filtered_data, axis=1)
                
                # # Calculate eps to allow a deviation of 30% from the mean, using at least half of the data points
                # mean = np.mean(np.mean(data_array, axis=0))
                # eps = 0.3 * mean
                
                # dbscan = DBSCAN(eps=eps, min_samples=len(data_array) // 2)
                # labels = dbscan.fit_predict(data_array)

                # unique_labels = set(labels)

                # # Find the cluster with the most points
                # largest_cluster_label = max(unique_labels, key=lambda lbl: np.sum(labels == lbl))
                # largest_cluster = data_array[labels == largest_cluster_label]
                
                # mean_data = np.mean(largest_cluster, axis=0)
                
                # if len(data_array.shape) <= 2:
                #     mean_data = np.mean(data_array, axis=1)
                # else:            
                #     # Filter outliers using the Interquartile Range (IQR) method
                #     filtered_data = []
                #     for i in range(data_array.shape[1]):
                #         column_data = data_array[:, i]
                #         q1 = np.percentile(column_data, 25)
                #         q3 = np.percentile(column_data, 75)
                #         iqr = q3 - q1
                #         lower_bound = q1 - 1.5 * iqr
                #         upper_bound = q3 + 1.5 * iqr
                #         filtered_column_data = column_data[(column_data >= lower_bound) & (column_data <= upper_bound)]

                #         filtered_data.append(filtered_column_data)
                        
                #     # Calculate the mean of the filtered data
                #     filtered_data = np.array(filtered_data)
                #     mean_data = np.mean(filtered_data, axis=1)
                
                # Clear the received data after aggregation
                self.received_data[region_id].clear()
                
                # Store the aggregated data                   
                async with self.aggregated_data_lock:
                    if region_id not in self.aggregated_data:
                        self.aggregated_data[region_id] = []
                    
                    self.aggregated_data[region_id].append({
                        "timestamp": time.time(),
                        "mean": mean_data
                    })