"""NVIDIA GPU monitoring backend using NVML.

Uses nvidia-ml-py for direct NVML bindings.
"""

import logging
from typing import Dict, List, Any, Optional

from .base import GPUBackend


class NvidiaBackend(GPUBackend):
    """NVIDIA GPU backend using NVML (NVIDIA Management Library)."""
    
    def __init__(self):
        self._nvml = None
        self._initialized = False
    
    @property
    def name(self) -> str:
        return "NVIDIA"
    
    def is_available(self) -> bool:
        """Check if NVML is available on this system."""
        try:
            import pynvml
            return True
        except ImportError:
            logging.debug("nvidia-ml-py not installed")
            return False
    
    def initialize(self) -> bool:
        """Initialize NVML."""
        if not self.is_available():
            return False
        
        try:
            import pynvml
            self._nvml = pynvml
            self._nvml.nvmlInit()
            self._initialized = True
            logging.info("NVML initialized successfully")
            return True
        except Exception as e:
            logging.debug(f"Failed to initialize NVML: {e}")
            self._initialized = False
            return False
    
    def get_gpus(self) -> List[Dict[str, Any]]:
        """Get NVIDIA GPU information."""
        if not self._initialized:
            if not self.initialize():
                return []
        
        gpus = []
        
        try:
            device_count = self._nvml.nvmlDeviceGetCount()
            
            for i in range(device_count):
                try:
                    handle = self._nvml.nvmlDeviceGetHandleByIndex(i)
                    
                    # Get basic info
                    name = self._nvml.nvmlDeviceGetName(handle)
                    if isinstance(name, bytes):
                        name = name.decode('utf-8')
                    
                    # Get UUID
                    uuid = self._nvml.nvmlDeviceGetUUID(handle)
                    if isinstance(uuid, bytes):
                        uuid = uuid.decode('utf-8')
                    
                    # Get utilization
                    utilization = self._nvml.nvmlDeviceGetUtilizationRates(handle)
                    load = utilization.gpu
                    
                    # Get memory info
                    memory = self._nvml.nvmlDeviceGetMemoryInfo(handle)
                    memory_used_mb = memory.used / (1024 ** 2)
                    memory_total_mb = memory.total / (1024 ** 2)
                    memory_util = (memory.used / memory.total) * 100 if memory.total > 0 else 0
                    vram_available_mb = (memory.total - memory.used) / (1024 ** 2)
                    
                    # Get clock speed (graphics clock in MHz)
                    try:
                        clock_speed = self._nvml.nvmlDeviceGetClockInfo(
                            handle, self._nvml.NVML_CLOCK_GRAPHICS
                        )
                        clock_str = f"{clock_speed}MHz"
                    except:
                        clock_str = "N/A"
                    
                    # Get temperature
                    try:
                        temp = self._nvml.nvmlDeviceGetTemperature(
                            handle, self._nvml.NVML_TEMPERATURE_GPU
                        )
                        temp_str = f"{temp}C"
                    except:
                        temp_str = "N/A"
                    
                    gpu_info = {
                        "id": i,
                        "name": name,
                        "vendor": "NVIDIA",
                        "type": f"NVIDIA {name}",
                        "load": f"{load:.1f}%",
                        "clock": clock_str,
                        "memory_util": f"{memory_util:.1f}%",
                        "memory_total": f"{memory_total_mb:.0f}MB",
                        "vram_available": f"{vram_available_mb:.0f}MB",
                        "temperature": temp_str,
                        "uuid": uuid
                    }
                    
                    gpus.append(gpu_info)
                    
                except Exception as e:
                    logging.debug(f"Failed to get info for NVIDIA GPU {i}: {e}")
                    continue
                    
        except Exception as e:
            logging.debug(f"Failed to enumerate NVIDIA GPUs: {e}")
        
        return gpus
    
    def cleanup(self) -> None:
        """Shutdown NVML."""
        if self._initialized and self._nvml:
            try:
                self._nvml.nvmlShutdown()
                self._initialized = False
                logging.info("NVML shutdown successfully")
            except Exception as e:
                logging.debug(f"Error shutting down NVML: {e}")
