import asyncio
import tenseal as ts
import enum
import json
import time
import struct
from utils.configParser import ConfigParser
from utils.socketClient import SocketClient
from utils.socketServer import SocketServer


class Evaluator:
    def __init__(self, configParser: ConfigParser):
        # Get messages enum from configuration
        self.messages = configParser.getMessagesEnum()

        # Save Coordinator connection info
        self.coordinator_connection = {
            "ip": configParser.getAddress("coordinator")[0],
            "port": configParser.getAddress("coordinator")[1]
        }

        # Get server address from configuration
        self.ip, self.port = configParser.getAddress("evaluator")

        # Create socket client instance
        self.socket_client = SocketClient(self.messages, verbose=False)

        # Create a storage for received data
        self.data = {
            "value": None,
            "count": 0
        }
        self.data_lock = asyncio.Lock()

        # Create a storage for the time to wait before sending data
        self.time_next_send_data = 0
        self.time_next_send_data_lock = asyncio.Lock()

        # Create socket server instance
        self.server = SocketServer(self.messages, lambda message_type, message_data: self.handle_message(
            message_type, message_data), verbose=False)

    async def start(self):
        # Get context and central server address from the Coordinator
        while True:
            try:
                self.context, self.central_server_connection = await self.get_context_and_address_from_coordinator()
                break
            except Exception as e:
                await asyncio.sleep(1)

        # Initialize the data storage
        self.data["value"] = ts.ckks_vector(self.context, [0.0])

        # Start the periodic task to send data to the central server
        self.task = asyncio.create_task(self.periodically_send_data_to_central_server())

        # Start the server
        await self.server.start_server(self.ip, self.port)

    async def stop(self):
        # Stop the server
        await self.server.stop_server()

        # Cancel the periodic aggregation task
        self.task.cancel()
        try:
            await self.task
        except asyncio.CancelledError:
            pass

    async def get_context_and_address_from_coordinator(self) -> tuple[ts.Context, dict]:
        # Request context from the coordinator
        message_type = self.messages.Evaluator_to_Coordinator_RequestContext
        message_data = b""
        context_data = await self.socket_client.send_message(self.coordinator_connection["ip"], self.coordinator_connection["port"], message_type, message_data)
        context = ts.context_from(context_data)

        # Request connection info from the coordinator
        message_type = self.messages.Evaluator_to_Coordinator_RequestConnectionInfo
        message_data = json.dumps({
            "ip": self.ip,
            "port": self.port
        })
        coordinator_data = await self.socket_client.send_message(self.coordinator_connection["ip"], self.coordinator_connection["port"], message_type, message_data)
        self.region_id = int.from_bytes(coordinator_data[:4], byteorder='big')
        connection_info = json.loads(coordinator_data[4:].decode('utf-8'))

        return context, connection_info

    async def handle_message(self, message_type: enum.Enum, message_data: bytes) -> bytes | str | None:
        print(f"Received message type: {message_type}, data length: {len(message_data)}")
        if message_type == self.messages.Device_to_Evaluator_PublishData:
            # Unserialize the data
            data_encrypted = ts.ckks_vector_from(self.context, message_data)

            # Add the data to the global storage
            async with self.data_lock:
                self.data["value"] += data_encrypted
                self.data["count"] += 1

            # Return the time to wait before sending data
            async with self.time_next_send_data_lock:
                await_time = max(0, self.time_next_send_data - time.time())
                return struct.pack('!f', await_time)

    async def send_data_to_central_server(self) -> int:
        # Serialize the data
        async with self.data_lock:
            data_bytes = self.region_id.to_bytes(4, 'big')
            data_bytes += self.data["value"].serialize()
            data_bytes += self.data["count"].to_bytes(4, 'big')

            # Reset the data after sending
            self.data["value"] = ts.ckks_vector(self.context, [0.0])
            self.data["count"] = 0

        # Send the data to the central server
        message_type = self.messages.Evaluator_to_CentralServer_PublishData
        result = await self.socket_client.send_message(self.central_server_connection["ip"], self.central_server_connection["port"], message_type, data_bytes)

        # Return the time for the next data sending
        await_time = struct.unpack('!f', result)[0]
        return await_time

    async def periodically_send_data_to_central_server(self):
        while True:
            try:
                # Gather data and send it to the central server
                await_time = await self.send_data_to_central_server()
            except Exception as e:
                await_time = 1

            async with self.time_next_send_data_lock:
                self.time_next_send_data = time.time() + await_time

            await asyncio.sleep(await_time)


async def main():
    # Load configuration file
    configParser = ConfigParser("config.json")
    evaluator = Evaluator(configParser)

    await evaluator.start()

    # Keep the evaluator running
    try:
        while True:
            await asyncio.sleep(1)
    except asyncio.CancelledError:
        pass

if __name__ == "__main__":
    asyncio.run(main())
