"""Apple Silicon GPU monitoring backend.

Provides GPU metrics for Apple Silicon Macs using ioreg.
"""

import platform
import subprocess
import re
import logging
from typing import Dict, List, Any, Optional

from .base import GPUBackend


class AppleBackend(GPUBackend):
    """Apple Silicon GPU backend using ioreg and system_profiler."""
    
    @property
    def name(self) -> str:
        return "Apple"
    
    def is_available(self) -> bool:
        """Check if running on Apple Silicon Mac."""
        return (platform.system() == 'Darwin' and 
                platform.machine() == 'arm64')
    
    def initialize(self) -> bool:
        """Apple backend doesn't require initialization."""
        return self.is_available()
    
    def get_gpus(self) -> List[Dict[str, Any]]:
        """Get Apple Silicon GPU information."""
        if not self.is_available():
            return []
        
        gpu_info = []
        
        # Get static info from system_profiler
        gpu_name = "Apple Silicon GPU"
        vram = "Unified"
        
        try:
            result = subprocess.run(
                ['system_profiler', 'SPDisplaysDataType'], 
                capture_output=True, text=True, check=True
            )
            output = result.stdout
            
            for line in output.splitlines():
                stripped = line.strip()
                # Parse chipset model
                if stripped.startswith("Chipset Model:"):
                    gpu_name = stripped.split(":", 1)[1].strip()
                # Parse VRAM info
                elif "VRAM" in stripped and ":" in stripped:
                    vram = stripped.split(":", 1)[1].strip()
        except Exception as e:
            logging.debug(f"Could not get Apple GPU info via system_profiler: {e}")
        
        # Try to get real-time GPU stats via ioreg
        gpu_load = "N/A"
        gpu_mem_used_mb = 0
        gpu_mem_total_mb = 0
        memory_util = "N/A"
        vram_available = "N/A"
        
        try:
            result = subprocess.run(
                ['ioreg', '-r', '-d', '1', '-c', 'IOAccelerator'],
                capture_output=True, text=True, timeout=2
            )
            if result.returncode == 0:
                output = result.stdout
                
                # Extract Device Utilization %
                match = re.search(r'"Device Utilization %"\s*=\s*(\d+)', output)
                if match:
                    gpu_load = f"{float(match.group(1)):.1f}%"
                
                # Extract In use system memory
                match = re.search(r'"In use system memory"\s*=\s*(\d+)', output)
                if match:
                    gpu_mem_used_mb = int(match.group(1)) / (1024 * 1024)
                
                # Extract Alloc system memory (total allocated)
                match = re.search(r'"Alloc system memory"\s*=\s*(\d+)', output)
                if match:
                    gpu_mem_total_mb = int(match.group(1)) / (1024 * 1024)
                    if gpu_mem_total_mb > 0:
                        memory_util = f"{(gpu_mem_used_mb / gpu_mem_total_mb) * 100:.1f}%"
                        vram_available = f"{gpu_mem_total_mb - gpu_mem_used_mb:.0f}MB"
        except Exception as e:
            logging.debug(f"ioreg GPU stats failed: {e}")
        
        # Apple Silicon doesn't expose clock speeds easily
        clock_str = "N/A"
        
        gpu_info.append({
            "id": 0,
            "name": gpu_name,
            "vendor": "Apple",
            "type": f"Apple {gpu_name}",
            "load": gpu_load,
            "clock": clock_str,
            "memory_util": memory_util,
            "memory_total": f"{gpu_mem_total_mb:.0f}MB" if gpu_mem_total_mb > 0 else vram,
            "vram_available": vram_available,
            "temperature": "N/A",
            "uuid": "apple-silicon"
        })
        
        return gpu_info
