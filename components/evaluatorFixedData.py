from components.evaluator import Evaluator
import tenseal as ts
import struct

class EvaluatorFixedData(Evaluator):
    def __init__(self, configParser, send_data_value: list[float] = [100.0]):
        super().__init__(configParser)
        self.send_data_value = send_data_value

    async def send_data_to_central_server(self) -> int:
        # Create data
        value = ts.ckks_vector(self.context, self.send_data_value)
        count = 1
            
        # Serialize the data
        async with self.data_lock:
            data_bytes = self.region_id.to_bytes(4, 'big')                  
            data_bytes += value.serialize()
            data_bytes += count.to_bytes(4, 'big')

            # Reset the data after sending
            self.data["value"] = ts.ckks_vector(self.context, [0.0])
            self.data["count"] = 0

        # Send the data to the central server
        message_type = self.messages.Evaluator_to_CentralServer_PublishData
        result = await self.socket_client.send_message(self.central_server_connection["ip"], self.central_server_connection["port"], message_type, data_bytes)

        # Return the time for the next data sending
        await_time = struct.unpack('!f', result)[0]
        return await_time