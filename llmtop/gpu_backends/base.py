"""Abstract base class for GPU monitoring backends.

This module defines the interface that all GPU backend implementations must follow.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional


class GPUBackend(ABC):
    """Abstract base class for GPU monitoring backends.
    
    Each GPU vendor backend must implement this interface to provide
    consistent GPU metrics across different hardware vendors.
    """
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Return the backend name (e.g., 'NVIDIA', 'Apple', 'AMD', 'Intel')."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if this backend is available on the current system.
        
        Returns:
            True if the backend can be used, False otherwise.
        """
        pass
    
    @abstractmethod
    def initialize(self) -> bool:
        """Initialize the backend.
        
        Returns:
            True if initialization succeeded, False otherwise.
        """
        pass
    
    @abstractmethod
    def get_gpus(self) -> List[Dict[str, Any]]:
        """Get information about all available GPUs.
        
        Returns:
            List of GPU information dictionaries with standardized keys:
            - id: GPU identifier (int)
            - name: GPU model name (str)
            - vendor: GPU vendor name (str)
            - type: Combined vendor + name for display (str)
            - load: GPU utilization percentage (str, e.g., "45.2%")
            - clock: GPU clock speed in MHz (str, e.g., "2500MHz")
            - memory_util: VRAM utilization percentage (str, e.g., "16.7%")
            - memory_total: Total VRAM in MB (str, e.g., "24576MB")
            - vram_available: Available VRAM in MB (str, e.g., "20480MB")
            - temperature: GPU temperature in Celsius (str, e.g., "65°C")
            - uuid: GPU unique identifier (str)
        """
        pass
    
    def cleanup(self) -> None:
        """Clean up backend resources.
        
        Override if backend requires explicit cleanup (e.g., NVML shutdown).
        """
        pass
