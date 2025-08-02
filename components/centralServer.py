import asyncio
import tenseal as ts
import enum
import time
import struct
import numpy as np
from utils.configParser import ConfigParser
from utils.socketServer import SocketServer


class CentralServer:
    def __init__(self, configParser: ConfigParser):
        # Get messages enum from configuration
        self.messages = configParser.getMessagesEnum()

        # Get the delay between data packets
        self.data_packet_delay = configParser.getDataPacketDelay()

        # Create the context for encryption
        self.context = self.create_context()

        # Create a storage for received data
        self.received_data = {}
        self.received_data_lock = asyncio.Lock()

        # Create a storage for aggregated data
        self.aggregated_data = {}
        self.aggregated_data_lock = asyncio.Lock()

        # Create a storage for the time to wait before sending data
        self.time_next_send_data = 0
        self.time_next_send_data_lock = asyncio.Lock()

        # Get server address from configuration
        self.ip, self.port = configParser.getAddress("central_server")

        # Create socket server instance
        self.server = SocketServer(self.messages, lambda message_type, message_data: self.handle_message(
            message_type, message_data), verbose=False)

    async def start(self):
        # Start the periodic task to aggregate data
        self.task = asyncio.create_task(self.periodically_aggregate_data())

        # Start the server
        await self.server.start_server(self.ip, self.port)

    async def stop(self):
        # Stop the server
        await self.server.stop_server()

        # Cancel the periodic aggregation task            
        async with self.aggregated_data_lock:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass

    def create_context(self) -> ts.Context:
        context = ts.context(
            ts.SCHEME_TYPE.CKKS,
            poly_modulus_degree=8192,
            coeff_mod_bit_sizes=[60, 40, 40, 60]
        )

        context.global_scale = 2**40
        context.generate_galois_keys()

        return context

    async def handle_message(self, message_type: enum.Enum, message_data: bytes) -> bytes | str | None:
        if message_type == self.messages.Coordinator_to_CentralServer_RequestContext:
            # Serialize the context
            context_bytes = self.context.serialize(
                save_public_key=True,
                save_galois_keys=True,
                save_secret_key=False
            )

            # Send the serialized context back to the client
            return context_bytes

        elif message_type == self.messages.Evaluator_to_CentralServer_PublishData:
            region_id = int.from_bytes(message_data[:4], 'big')
            # Decrypt the received data
            data_encrypted = ts.ckks_vector_from(
                self.context, message_data[4:-4])
            data_count = int.from_bytes(message_data[-4:], 'big')
            results = data_encrypted.decrypt()

            if data_count != 0:
                # Average the decrypted data
                results = [result / data_count for result in results]

                async with self.received_data_lock:
                    if region_id not in self.received_data:
                        # Initialize the list for the region if it doesn't exist
                        self.received_data[region_id] = []
                        
                    # Store the decrypted data in the global list
                    self.received_data[region_id].append(results)

            # Return the time to wait before sending data again
            async with self.time_next_send_data_lock:
                await_time = max(0, self.time_next_send_data - time.time())
                return struct.pack('!f', await_time)
            
    async def aggregate_data(self) -> None:
        async with self.received_data_lock:
            for region_id, data in self.received_data.items():
                if len(data) == 0:
                    continue
                
                # Convert the received data to a NumPy array and calculate the mean
                data_array = np.array(data)
                mean_data = np.mean(data_array, axis=0)
                
                # Clear the received data for this region after aggregation
                self.received_data[region_id].clear()
                
                async with self.aggregated_data_lock:
                    if region_id not in self.aggregated_data:
                        self.aggregated_data[region_id] = []
                    
                    self.aggregated_data[region_id].append({
                        "timestamp": time.time(),
                        "mean": mean_data
                    })

    async def periodically_aggregate_data(self):
        while True:
            await_time = max(0, self.time_next_send_data - time.time())
            await asyncio.sleep(await_time)

            await self.aggregate_data()

            async with self.time_next_send_data_lock:
                self.time_next_send_data = time.time() + self.data_packet_delay/1000
                
    async def get_aggregated_data(self) -> dict:
        async with self.aggregated_data_lock:
            # Return a copy of the aggregated data
            return self.aggregated_data.copy()


async def main():
    # Load configuration file
    configParser = ConfigParser("config.json")
    centralServer = CentralServer(configParser)

    await centralServer.start()

    # Keep the server running
    try:
        while True:
            await asyncio.sleep(1)
    except asyncio.CancelledError:
        pass

if __name__ == "__main__":
    asyncio.run(main())
