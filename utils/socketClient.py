import asyncio
import enum

class SocketClient:
    def __init__(self, messages: enum.Enum, verbose: bool = True):
        self.messages = messages
        self.verbose = verbose

    async def send_message(self, ip: str, port: int, message_type: enum.Enum, message: bytes | str | None) -> bytes | str | None:
        reader, writer = await asyncio.open_connection(ip, port)
        try:
            if isinstance(message, bytes):
                message_data = message
            else:
                message_data = message.encode()
                
            # Prepare message
            message_id = message_type.value.to_bytes(4, 'big')
            message_size = len(message_data).to_bytes(4, 'big')

            # Send size + ID + data
            writer.write(message_size)
            writer.write(message_id)
            writer.write(message_data)
            await writer.drain()

            # Wait for response size
            response_size_bytes = await reader.readexactly(4)
            response_size = int.from_bytes(response_size_bytes, 'big')

            # Wait for response data
            response_data = await reader.readexactly(response_size)
            if self.verbose:
                print(f"[+] Received response: {response_data}")

            return response_data

        except (ConnectionResetError, asyncio.IncompleteReadError):
            if self.verbose:
                print("[!] Connection lost or server closed the connection unexpectedly")

        finally:
            writer.close()
            await writer.wait_closed()
