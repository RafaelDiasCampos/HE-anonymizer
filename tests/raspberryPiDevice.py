from utils.configParser import ConfigParser
from components.device import Device
import asyncio

def get_cpu_frequency():
    try:
        with open("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq", "r") as f:
            freq = int(f.readline().strip()) / 1000  # Convert kHz to MHz
            return freq
    except FileNotFoundError:
        return None

def get_raspberry_pi_temperature():
    try:
        with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
            temp_str = f.readline()
            temp_c = float(temp_str) / 1000.0
            return temp_c
    except FileNotFoundError:
        return None
    
def query_sensors():
    temperature = get_raspberry_pi_temperature()
    cpu_frequency = get_cpu_frequency()
    
    print(f"Temperature: {temperature} °C, CPU Frequency: {cpu_frequency} MHz")
    
    return [temperature, cpu_frequency]

async def startDevice():
    configParser = ConfigParser("config.json")
    
    # Initialize the device with the configuration parser
    device = Device(configParser, data_gatherer=query_sensors)
    
    # Start the device
    await device.start()
    
    # Keep the device running
    while True:
        try:
            await asyncio.sleep(1)
        except asyncio.CancelledError:
            break
    
def main():
    try:
        asyncio.run(startDevice())
    except KeyboardInterrupt:
        print("Device stopped by user.")
    except Exception as e:
        print(f"An error occurred: {e}")
        
if __name__ == "__main__":
    main()