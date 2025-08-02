import asyncio
import tenseal as ts
import json
import struct
from utils.configParser import ConfigParser
from utils.socketClient import SocketClient


class Device:
    def __init__(self, configParser: ConfigParser, data_gatherer: callable, region_id: int = 0):
        self.data_gatherer = data_gatherer
        self.region_id = region_id
        
        # Get messages enum from configuration
        self.messages = configParser.getMessagesEnum()

        # Save Coordinator connection info
        self.coordinator_connection = {
            "ip": configParser.getAddress("coordinator")[0],
            "port": configParser.getAddress("coordinator")[1]
        }

        # Create socket client instance
        self.socket_client = SocketClient(self.messages, verbose=False)

    async def start(self):
        # Request context and evaluators addresses from the Coordinator
        while True:
            try:
                self.context, self.evaluators = await self.get_context_and_evaluators_from_coordinator()
                break
            except Exception as e:
                await asyncio.sleep(1)

        # Start the periodic task to send data to evaluators
        self.task = asyncio.create_task(
            self.periodically_send_data_to_evaluators())

    async def stop(self):
        # Stop the periodic task
        self.task.cancel()
        
        try:
            await self.task
        except asyncio.CancelledError:
            pass

    async def get_context_and_evaluators_from_coordinator(self) -> tuple[ts.Context, list[dict]]:
        # Request context from the coordinator
        message_type = self.messages.Device_to_Coordinator_RequestContext
        message_data = self.region_id.to_bytes(4, byteorder='big')
        context_data = await self.socket_client.send_message(self.coordinator_connection["ip"], self.coordinator_connection["port"], message_type, message_data)
        context = ts.context_from(context_data)

        # Request connection info from the coordinator
        message_type = self.messages.Device_to_Coordinator_RequestConnectionInfo
        message_data = b""
        connection_info = await self.socket_client.send_message(self.coordinator_connection["ip"], self.coordinator_connection["port"], message_type, message_data)
        connection_info = json.loads(connection_info)

        return context, connection_info

    async def send_data_to_evaluators(self) -> int:
        data = self.data_gatherer()

        # Encrypt and serialize the data
        encrypted_data = ts.ckks_vector(self.context, data)
        data_bytes = encrypted_data.serialize()

        # Send the data to the evaluators
        message_type = self.messages.Device_to_Evaluator_PublishData

        results = [
            await self.socket_client.send_message(evaluator_info["ip"], evaluator_info["port"], message_type, data_bytes)
            for evaluator_info in self.evaluators
        ]

        # Unpack the time for the next data sending
        await_times = [
            struct.unpack('!f', result)[0]
            for result in results
        ]

        # Calculate the minimum await time
        await_time = min(await_times) if await_times else 0

        return await_time

    async def periodically_send_data_to_evaluators(self):
        while True:
            try:
                # Gather data and send it to evaluators
                await_time = await self.send_data_to_evaluators()
            except Exception as e:
                await_time = 1
                
            await asyncio.sleep(await_time)


async def main():
    # Load configuration file
    configParser = ConfigParser("config.json")
    
    # Define a simple data gathering function
    def data_gatherer() -> list[int | float]:
        return [23, 42]
    
    device = Device(configParser, data_gatherer)

    await device.start()

    # Keep the device running
    try:
        while True:
            await asyncio.sleep(1)
    except asyncio.CancelledError:
        pass

if __name__ == "__main__":
    asyncio.run(main())
