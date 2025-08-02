import json
import enum

class ConfigParser:
    def __init__(self, config_path: str):
        with open(config_path, 'r') as file:
            self.config = json.load(file)

    def getAddress(self, device: str) -> tuple[str, int]:
        if "addresses" not in self.config:
            raise ValueError("Addresses not found in configuration.")
        
        if device not in self.config["addresses"]:
            raise ValueError(f"Device '{device}' not found in configuration.")
        
        ip = self.config["addresses"][device]["ip"]
        port = self.config["addresses"][device]["port"]
        return (ip, port)
    
    def getMessagesEnum(self) -> enum.Enum:
        if "messages" not in self.config:
            raise ValueError("Messages not found in configuration.")
        
        messages = self.config["messages"]
        
        def sanitize_enum_key(key):
            return key.replace('->', '_to_').replace(':', '_')

        MessageType = enum.Enum(
            'MessageType',
            {sanitize_enum_key(k): v for k, v in messages.items()}
        )
        
        return MessageType
    
    def getDataPacketDelay(self) -> int:
        if "data_packet_delay" not in self.config:
            raise ValueError("Data packet delay not found in configuration.")
        
        return self.config["data_packet_delay"]