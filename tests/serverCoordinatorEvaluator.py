from utils.configParser import ConfigParser
from components.centralServer import CentralServer
from components.coordinator import Coordinator
from components.evaluator import Evaluator
import asyncio

async def start_server_coordinator_evaluator():
    configParser = ConfigParser("config.json")
    
    # Create instances of the components
    centralServer = CentralServer(configParser)
    coordinator = Coordinator(configParser)
    evaluator = Evaluator(configParser)
    
    # Start the components
    await asyncio.gather(
        centralServer.start(),
        coordinator.start(),
        evaluator.start()
    )

    last_aggregated_n = 0
    while True:
        # Run the server for a specified duration
        await asyncio.sleep(1)

        # Collect aggregated data from the central server
        aggregated_data = await centralServer.get_aggregated_data()
    
        if 0 not in aggregated_data or len(aggregated_data[0]) <= last_aggregated_n:
            continue
        
        last_aggregated_n = len(aggregated_data[0])
        latest_entry = max(aggregated_data[0], key=lambda x: x['timestamp'])['mean']
        
        cpu_temperature, cpu_frequency = latest_entry[0], latest_entry[1]
        
        print(f"Aggregated Data - CPU Temperature: {cpu_temperature:.3f} °C, CPU Frequency: {cpu_frequency:.2f} MHz")
        

def main():
    try:
        asyncio.run(start_server_coordinator_evaluator())
    except KeyboardInterrupt:
        print("Server stopped by user.")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()