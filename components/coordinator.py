import asyncio
import tenseal as ts
import enum
import random
import json
from utils.configParser import ConfigParser
from utils.socketClient import SocketClient
from utils.socketServer import SocketServer


class Coordinator:
    def __init__(self, configParser: ConfigParser, n_evaluators_assign: int = 1, n_regions: int = 1):
        self.n_evaluators_assign = n_evaluators_assign
        self.n_regions = n_regions
        
        # Get messages enum from configuration
        self.messages = configParser.getMessagesEnum()

        # Save Central Server connection info
        self.central_server_connection = {
            "ip": configParser.getAddress("central_server")[0],
            "port": configParser.getAddress("central_server")[1]
        }

        # Create a list of evaluators for every region
        self.evaluators = {}
        self.last_evaluator_region_id = 0
        self.last_evaluator_id = {}
        
        for region_id in range(self.n_regions):
            self.evaluators[region_id] = []
            self.last_evaluator_id[region_id] = 0
            
        self.evaluators_lock = asyncio.Lock()

        # Get server address from configuration
        self.ip, self.port = configParser.getAddress("coordinator")

        # Create socket server instance
        self.server = SocketServer(self.messages, lambda message_type, message_data: self.handle_message(
            message_type, message_data), verbose=False)

    async def start(self):
        # Create the context for encryption from the server
        while True:
            try:
                self.context = await self.get_context_from_server()
                break
            except Exception as e:
                await asyncio.sleep(1)
            

        # Start the server
        await self.server.start_server(self.ip, self.port)

    async def stop(self):
        # Stop the server
        await self.server.stop_server()

    async def get_context_from_server(self) -> ts.Context:
        # Create socket client instance
        central_server = SocketClient(self.messages, verbose=False)

        # Request context from the central server
        message_type = self.messages.Coordinator_to_CentralServer_RequestContext
        message_data = b""
        context_data = await central_server.send_message(self.central_server_connection["ip"], self.central_server_connection["port"], message_type, message_data)

        return ts.context_from(context_data)

    async def handle_message(self, message_type: enum.Enum, message_data: bytes) -> bytes | str | None:
        if message_type == self.messages.Device_to_Coordinator_RequestContext or message_type == self.messages.Evaluator_to_Coordinator_RequestContext:
            # Serialize the context
            context_bytes = self.context.serialize(
                save_public_key=True,
                save_galois_keys=True,
                save_secret_key=False
            )

            # Send the serialized context back to the client
            return context_bytes

        elif message_type == self.messages.Device_to_Coordinator_RequestConnectionInfo:
            # Read the region ID from the message data
            region_id = int.from_bytes(message_data, byteorder='big')
            
            async with self.evaluators_lock:
                # Assign at most n_evaluators_assign evaluators to the device, starting from the last assigned evaluator
                selected_evaluators = []

                for _ in range(self.n_evaluators_assign):
                    # If there are no evaluators, break the loop
                    if not self.evaluators[region_id]:
                        break
                    
                    self.last_evaluator_id[region_id] = (self.last_evaluator_id[region_id] + 1) % len(self.evaluators[region_id])
                    
                    # Select the next evaluator
                    selected_evaluator = self.evaluators[region_id][self.last_evaluator_id[region_id]]
                    
                    # If the selected evaluator is already in the list, stop adding more (reached the end of the list)
                    if selected_evaluator in selected_evaluators:
                        break
                    
                    # Add the selected evaluator to the list
                    selected_evaluators.append(selected_evaluator)
            
            # Return the connection info as a json string
            return json.dumps(selected_evaluators)

        elif message_type == self.messages.Evaluator_to_Coordinator_RequestConnectionInfo:
            # Add the evaluator to the list
            evaluator_info = json.loads(message_data.decode('utf-8'))
            async with self.evaluators_lock:                
                # Add the evaluator to the next region
                self.last_evaluator_region_id = (self.last_evaluator_region_id + 1) % self.n_regions
                self.evaluators[self.last_evaluator_region_id].append(
                    {"ip": evaluator_info["ip"], "port": evaluator_info["port"]})

                # Return the Evaluator region ID and Central Server connection info
                return_data = self.last_evaluator_region_id.to_bytes(4, byteorder='big') + json.dumps(self.central_server_connection).encode('utf-8')
                return return_data


async def main():
    # Load configuration file
    configParser = ConfigParser("config.json")
    coordinator = Coordinator(configParser)

    await coordinator.start()

    # Keep the coordinator running
    try:
        while True:
            await asyncio.sleep(1)
    except asyncio.CancelledError:
        pass

if __name__ == "__main__":
    asyncio.run(main())
