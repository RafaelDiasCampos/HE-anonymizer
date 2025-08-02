import asyncio
import enum

class SocketServer:
    def __init__(self, messages: enum.Enum, handler: callable, verbose: bool = True):
        self.messages = messages
        self.handler = handler
        self.verbose = verbose
        
        self.server = None
        self.server_task = None

    async def handle_client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        if self.verbose:
            addr = writer.get_extra_info('peername')
            print(f"[+] New connection from {addr}")

        try:
            # Read the message size and ID
            message_size = int.from_bytes(await reader.readexactly(4), 'big')        
            message_id = int.from_bytes(await reader.readexactly(4), 'big')
            
            # Read the message data
            message_data = await reader.readexactly(message_size)
            
            # Convert message ID to enum
            message_type = self.messages(message_id)
            if self.verbose:
                print(f"[{addr}] Received message type: {message_type.name}, data: {message_data}")
            
            # Call the handler with the message type and data
            response = await self.handler(message_type, message_data)
            
            # Send response back to the client
            if response:
                if isinstance(response, bytes):
                    response_data = response
                else:
                    response_data = response.encode()
                response_size = len(response_data)
                writer.write(response_size.to_bytes(4, 'big'))
                writer.write(response_data)
                await writer.drain()

        except (asyncio.IncompleteReadError, ConnectionResetError):
            if self.verbose:
                print(f"[!] Connection lost with {addr}")

        finally:
            try:
                writer.close()
                await writer.wait_closed()
            except Exception as e:
                pass

    async def start_server(self, ip: str, port: int) -> None:
        self.server = await asyncio.start_server(self.handle_client, ip, port)
        addr = self.server.sockets[0].getsockname()
        
        if self.verbose:
            print(f"[*] Server listening on {addr}")

        self.server_task = asyncio.create_task(self.server.serve_forever())
        
    async def stop_server(self) -> None:
        if self.verbose:
            print("[*] Stopping server...")

        if self.server:
            self.server.close()
            await self.server.wait_closed()

        if self.server_task:
            self.server_task.cancel()
            try:
                await self.server_task
            except asyncio.CancelledError:
                pass

        if self.verbose:
            print("[*] Server stopped.")