from components.centralServer import CentralServer
from components.coordinator import Coordinator
from components.evaluator import Evaluator
from components.device import Device
from utils.configParser import ConfigParser
import asyncio


class Runner:
    @staticmethod
    async def run(centralServer: CentralServer,
                  coordinator: Coordinator,
                  evaluators: list[Evaluator],
                  device: list[Device],
                  n_data: int = 10) -> list[dict]:
        # Start the components
        await asyncio.gather(
            centralServer.start(),
            coordinator.start(),
            *(evaluator.start() for evaluator in evaluators),
            *(dev.start() for dev in device)
        )

        while True:
            # Run the server for a specified duration
            await asyncio.sleep(1)

            # Collect aggregated data from the central server
            aggregated_data = await centralServer.get_aggregated_data()
            
            if 0 in aggregated_data and len(aggregated_data[0]) >= n_data:
                break

        # Stop the components
        await asyncio.gather(
            centralServer.stop(),
            coordinator.stop(),
            *(evaluator.stop() for evaluator in evaluators),
            *(dev.stop() for dev in device)
        )

        return aggregated_data[0]


async def main():
    # Load configuration file
    configParser = ConfigParser("config.json")

    # Create instances of the components
    centralServer = CentralServer(configParser)
    coordinator = Coordinator(configParser)
    evaluator = Evaluator(configParser)
    device = Device(configParser, data_gatherer=lambda: [
                    23, 42])  # Example data gathering function

    data = await Runner.run(
        centralServer=centralServer,
        coordinator=coordinator,
        evaluators=[evaluator],
        device=[device],
        n_data=5
    )

    print("Aggregated Data:", data)

if __name__ == "__main__":
    asyncio.run(main())
