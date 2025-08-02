from utils.configParser import ConfigParser
from components.centralServer import CentralServer
from components.centralServerFiltered import CentralServerFiltered
from components.coordinator import Coordinator
from components.evaluator import Evaluator
from components.evaluatorFixedData import EvaluatorFixedData
from components.device import Device
from utils.runner import Runner
import asyncio
import random
from copy import deepcopy
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import json


async def run_single_experiment_malicious_devices(configParser: ConfigParser,
                                                  n_devices: int,
                                                  n_malicous_devices: int,
                                                  n_evaluators: int,
                                                  base_data_value: int = 10,
                                                  data_error_multiplier: float = 10.0,
                                                  n_data: int = 1,
                                                  use_filtered: bool = False) -> list[dict]:
    # Make a deep copy of the configuration to avoid modifying the original
    configParserCopy = deepcopy(configParser)

    # Create instances of the central servers and coordinator
    if not use_filtered:
        centralServer = CentralServer(configParserCopy)
    else:
        centralServer = CentralServerFiltered(configParserCopy)
    coordinator = Coordinator(configParserCopy)

    # Create instances of the evaluators
    evaluators = []
    for _ in range(n_evaluators):
        evaluator = Evaluator(configParserCopy)
        evaluators.append(evaluator)

        # Increment the port for each evaluator to avoid conflicts
        configParserCopy.config["addresses"]["evaluator"]["port"] += 1

    # Create instances of the devices
    devices = []

    for i in range(n_devices):
        # Randomize the base data value slightly
        device_data = base_data_value * random.uniform(0.95, 1.05) 
        
        if i < n_malicous_devices:
            # Malicious device will send incorrect data
            device = Device(
                configParserCopy,
                data_gatherer=lambda: [device_data * data_error_multiplier]
            )
        else:
            # Normal device will send correct data
            device = Device(
                configParserCopy,
                data_gatherer=lambda: [device_data]
            )

        devices.append(device)

    # Run the components using the Runner class
    aggregated_data = await Runner.run(
        centralServer=centralServer,
        coordinator=coordinator,
        evaluators=evaluators,
        device=devices,
        n_data=n_data
    )

    return aggregated_data


async def run_multiple_experiment_malicious_devices(configParser: ConfigParser,
                                                    n_devices: int,
                                                    n_evaluators: int,
                                                    base_data_value: int = 10,
                                                    data_error_multiplier: float = 10.0,
                                                    n_data: int = 1,
                                                    use_filtered: bool = False) -> np.ndarray:

    results = np.array([])

    # Run experiments with varying numbers of malicious devices
    for n_malicous_devices in range(0, n_devices + 1):
        aggregated_data = await run_single_experiment_malicious_devices(
            configParser=configParser,
            n_devices=n_devices,
            n_malicous_devices=n_malicous_devices,
            n_evaluators=n_evaluators,
            base_data_value=base_data_value,
            data_error_multiplier=data_error_multiplier,
            n_data=n_data,
            use_filtered=use_filtered
        )

        # Use the last entry in the aggregated data to get the mean value
        value = aggregated_data[-1]["mean"][0]
        results = np.append(results, value)

    return results

async def experiment_malicious_devices(list_n_evaluators: list[int] = [1], n_devices: int = 10):
    # Load configuration file
    configParser = ConfigParser("config.json")
    
    base_data_value = 10
    data_error_multiplier = 10.0
    n_data = 15
    
    results = []

    # Run the experiments with malicious devices
    for n_evaluators in list_n_evaluators:
        print(f"Running experiment with {n_devices} devices and {n_evaluators} evaluator{'s' if n_evaluators > 1 else ''}...")
        
        results_normal = await run_multiple_experiment_malicious_devices(
            configParser=configParser,
            n_devices=n_devices,
            n_evaluators=n_evaluators,
            base_data_value=base_data_value,
            data_error_multiplier=data_error_multiplier,
            n_data=n_data,
            use_filtered=False
        )
        
        results_filtered = await run_multiple_experiment_malicious_devices(
            configParser=configParser,
            n_devices=n_devices,
            n_evaluators=n_evaluators,
            base_data_value=base_data_value,
            data_error_multiplier=data_error_multiplier,
            n_data=n_data,
            use_filtered=True
        )
        
        results.append( {
            "n_evaluators": n_evaluators,
            "results_normal": results_normal.tolist(),
            "results_filtered": results_filtered.tolist()
        })
        
        # Plot the results
        # plot_results(results_normal, results_filtered, n_evaluators)
    
    return results

def plot_results(results_normal: np.ndarray, results_filtered: np.ndarray, n_evaluators: int):
    n_devices = len(results_normal) - 1

    sns.set(style="whitegrid")
    plt.figure(figsize=(10, 6))
    sns.lineplot(x=np.arange(n_devices + 1), y=results_normal, label='Without filtered', marker='o')
    sns.lineplot(x=np.arange(n_devices + 1), y=results_filtered, label='With filtered', marker='o')
    plt.title(f'Impact of Malicious Devices on Aggregated Data ({n_evaluators} Evaluator{'s' if n_evaluators > 1 else ''})')
    plt.xlabel('Percentage of Malicious Devices')
    plt.ylabel('Aggregated Mean Value')
    plt.xticks(np.arange(n_devices + 1), [f"{i/n_devices:.0%}" for i in range(n_devices + 1)])
    plt.legend()
    plt.tight_layout()
    plt.savefig("malicious_devices_impact.png")
    plt.show()
    
    print("Experiment completed successfully.")
    
async def run_single_experiment_malicious_evaluators(configParser: ConfigParser,
                                                  n_evaluators: int,
                                                  n_malicious_evaluators: int,
                                                  base_data_value: int = 10,
                                                  data_error_multiplier: float = 10.0,
                                                  n_data: int = 1,
                                                  use_filtered: bool = False) -> list[dict]:
    # Make a deep copy of the configuration to avoid modifying the original
    configParserCopy = deepcopy(configParser)

    # Create instances of the central servers and coordinator
    if not use_filtered:
        centralServer = CentralServer(configParserCopy)
    else:
        centralServer = CentralServerFiltered(configParserCopy)
    coordinator = Coordinator(configParserCopy)

    # Create instances of the evaluators
    evaluators = []
    for i in range(n_evaluators):
        # Randomize the base data value slightly
        evaluator_data = base_data_value * random.uniform(0.95, 1.05)
        
        if i < n_malicious_evaluators:
            # Malicious evaluator will send incorrect data
            evaluator = EvaluatorFixedData(
                configParserCopy,
                send_data_value=[evaluator_data * data_error_multiplier]
            )
        else:
            # Normal evaluator will send correct data
            evaluator =  EvaluatorFixedData(
                configParserCopy,
                send_data_value=[evaluator_data]
            )
            
        evaluators.append(evaluator)

        # Increment the port for each evaluator to avoid conflicts
        configParserCopy.config["addresses"]["evaluator"]["port"] += 1

    # No need to create devices for this experiment
    devices = []

    # Run the components using the Runner class
    aggregated_data = await Runner.run(
        centralServer=centralServer,
        coordinator=coordinator,
        evaluators=evaluators,
        device=devices,
        n_data=n_data
    )

    return aggregated_data

async def run_multiple_experiment_malicious_evaluators(configParser: ConfigParser,
                                                    n_evaluators: int,
                                                    base_data_value: int = 10,
                                                    data_error_multiplier: float = 10.0,
                                                    n_data: int = 1,
                                                    use_filtered: bool = False) -> np.ndarray:

    results = np.array([])

    # Run experiments with varying numbers of malicious evaluators
    for n_malicous_evaluators in range(0, n_evaluators + 1):
        aggregated_data = await run_single_experiment_malicious_evaluators(
            configParser=configParser,
            n_evaluators=n_evaluators,
            n_malicious_evaluators=n_malicous_evaluators,
            base_data_value=base_data_value,
            data_error_multiplier=data_error_multiplier,
            n_data=n_data,
            use_filtered=use_filtered
        )

        # Use the last entry in the aggregated data to get the mean value
        value = aggregated_data[-1]["mean"][0]
        results = np.append(results, value)

    return results

async def experiment_malicious_evaluators(list_n_evaluators: list[int] = [1]):
    # Load configuration file
    configParser = ConfigParser("config.json")
    
    base_data_value = 10
    data_error_multiplier = 10.0
    n_data = 5
    
    results = []

    # Run the experiments with malicious devices
    for n_evaluators in list_n_evaluators:
        print(f"Running experiment with {n_evaluators} evaluator{'s' if n_evaluators > 1 else ''}...")
        
        results_normal = await run_multiple_experiment_malicious_evaluators(
            configParser=configParser,
            n_evaluators=n_evaluators,
            base_data_value=base_data_value,
            data_error_multiplier=data_error_multiplier,
            n_data=n_data,
            use_filtered=False
        )
        
        results_filtered = await run_multiple_experiment_malicious_evaluators(
            configParser=configParser,
            n_evaluators=n_evaluators,
            base_data_value=base_data_value,
            data_error_multiplier=data_error_multiplier,
            n_data=n_data,
            use_filtered=True
        )
        
        results.append( {
            "n_evaluators": n_evaluators,
            "results_normal": results_normal.tolist(),
            "results_filtered": results_filtered.tolist()
        })
        
        # Plot the results
        # plot_results(results_normal, results_filtered, n_evaluators)
    
    return results


async def main():  
    results_devices = await experiment_malicious_devices(list_n_evaluators=[1, 5, 10, 20], n_devices=10)
    results_evaluators = await experiment_malicious_evaluators(list_n_evaluators=[1, 5, 10, 20])
    
    data = {
        "results_devices": results_devices,
        "results_evaluators": results_evaluators
    }
    
    # Save the results to a JSON file
    with open("experiment_results.json", "w") as f:
        json.dump(data, f, indent=4)

if __name__ == "__main__":
    asyncio.run(main())
