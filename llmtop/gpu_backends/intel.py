"""Intel GPU monitoring backend (stub).

oneAPI Level Zero support for Intel GPUs.
TODO: Implement using level-zero or pylevelzero when available.
"""

import logging
import platform
from typing import Dict, List, Any

from .base import GPUBackend


class IntelBackend(GPUBackend):
    """Intel GPU backend (placeholder for oneAPI Level Zero implementation)."""
    
    @property
    def name(self) -> str:
        return "Intel"
    
    def is_available(self) -> bool:
        """Check if Intel GPUs are available.
        
        Currently detects presence but doesn't implement collection.
        Could use level-zero API or Intel GPU tools.
        """
        # On Linux, check for Intel GPU in lspci or sysfs
        if platform.system() == 'Linux':
            try:
                import subprocess
                result = subprocess.run(
                    ['lspci'], capture_output=True, text=True, timeout=5
                )
                if result.returncode == 0:
                    # Look for Intel graphics devices
                    for line in result.stdout.splitlines():
                        if 'VGA' in line and 'Intel' in line:
                            logging.info("Intel GPU detected (stub backend)")
                            return True
            except:
                pass
        
        # Could also check for Intel GPU in /sys/class/drm
        return False
    
    def initialize(self) -> bool:
        """Initialize Intel backend (not yet implemented)."""
        logging.warning("Intel GPU backend not yet implemented")
        return False
    
    def get_gpus(self) -> List[Dict[str, Any]]:
        """Get Intel GPU information (not yet implemented)."""
        logging.warning("Intel GPU data collection not yet implemented")
        return []
