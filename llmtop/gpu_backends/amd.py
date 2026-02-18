"""AMD GPU monitoring backend (stub).

ROCm/HIP support for AMD GPUs.
TODO: Implement using rocm-smi or python bindings when available.
"""

import logging
import platform
from typing import Dict, List, Any

from .base import GPUBackend


class AmdBackend(GPUBackend):
    """AMD GPU backend (placeholder for ROCm/HIP implementation)."""
    
    @property
    def name(self) -> str:
        return "AMD"
    
    def is_available(self) -> bool:
        """Check if AMD GPUs are available.
        
        Currently detects presence but doesn't implement collection.
        Could use rocm-smi command or ROCm Python bindings.
        """
        # On macOS, check for AMD GPUs via system_profiler
        if platform.system() == 'Darwin':
            try:
                import subprocess
                result = subprocess.run(
                    ['system_profiler', 'SPDisplaysDataType'],
                    capture_output=True, text=True, timeout=5
                )
                if result.returncode == 0 and 'AMD' in result.stdout:
                    logging.info("AMD GPU detected on macOS (stub backend)")
                    return True
            except:
                pass
        
        # On Linux, could check for /sys/class/kfd/kfd/topology/nodes
        # or rocm-smi command availability
        if platform.system() == 'Linux':
            try:
                import shutil
                if shutil.which('rocm-smi'):
                    logging.info("ROCm SMI available (stub backend)")
                    return True
            except:
                pass
        
        return False
    
    def initialize(self) -> bool:
        """Initialize AMD backend (not yet implemented)."""
        logging.warning("AMD GPU backend not yet implemented")
        return False
    
    def get_gpus(self) -> List[Dict[str, Any]]:
        """Get AMD GPU information (not yet implemented)."""
        logging.warning("AMD GPU data collection not yet implemented")
        return []
