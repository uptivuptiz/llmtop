"""GPU backend management module.

Provides a unified interface for monitoring GPUs from different vendors.
Automatically detects and uses the appropriate backend based on the system.
"""

import platform
import logging
from typing import List, Dict, Any

from .base import GPUBackend
from .nvidia import NvidiaBackend
from .apple import AppleBackend
from .amd import AmdBackend
from .intel import IntelBackend


class BackendManager:
    """Manages GPU backends with platform-aware priority.
    
    Automatically detects available GPU backends and provides a unified
    interface for collecting GPU metrics across different vendors.
    
    Backend Priority:
    - macOS: Apple Silicon -> AMD -> NVIDIA -> Intel
    - Linux: NVIDIA -> AMD -> Intel
    - Windows: Skip (not supported)
    """
    
    def __init__(self):
        self._backends: List[GPUBackend] = []
        self._initialized_backends: List[GPUBackend] = []
        self._detect_backends()
    
    def _detect_backends(self) -> None:
        """Detect and register available backends based on platform."""
        current_platform = platform.system()
        
        # Define backend priority order based on platform
        if current_platform == 'Darwin':
            # macOS: Apple Silicon first, then AMD, then NVIDIA, then Intel
            backend_order = [
                AppleBackend(),
                AmdBackend(),
                NvidiaBackend(),
                IntelBackend()
            ]
            logging.debug("Using macOS backend priority: Apple -> AMD -> NVIDIA -> Intel")
        elif current_platform == 'Linux':
            # Linux: NVIDIA first, then AMD, then Intel
            backend_order = [
                NvidiaBackend(),
                AmdBackend(),
                IntelBackend()
            ]
            logging.debug("Using Linux backend priority: NVIDIA -> AMD -> Intel")
        elif current_platform == 'Windows':
            # Windows: Not supported for now
            logging.warning("Windows GPU monitoring not yet supported")
            return
        else:
            logging.warning(f"Unknown platform: {current_platform}")
            return
        
        # Register backends that are available
        for backend in backend_order:
            if backend.is_available():
                self._backends.append(backend)
                logging.debug(f"Registered backend: {backend.name}")
        
        if not self._backends:
            logging.info("No GPU backends available on this system")
    
    def initialize(self) -> bool:
        """Initialize all registered backends.
        
        Returns:
            True if at least one backend was initialized successfully.
        """
        for backend in self._backends:
            try:
                if backend.initialize():
                    self._initialized_backends.append(backend)
                    logging.info(f"Initialized backend: {backend.name}")
            except Exception as e:
                logging.debug(f"Failed to initialize {backend.name} backend: {e}")
        
        return len(self._initialized_backends) > 0
    
    def get_all_gpus(self) -> List[Dict[str, Any]]:
        """Get information from all available GPUs.
        
        Tries each initialized backend and collects GPU information.
        If a backend fails during collection, it's skipped and we continue
        with the next one.
        
        Returns:
            List of GPU information dictionaries from all backends.
        """
        all_gpus = []
        
        if not self._initialized_backends:
            # Try to initialize if not already done
            if not self.initialize():
                return []
        
        for backend in self._initialized_backends:
            try:
                gpus = backend.get_gpus()
                all_gpus.extend(gpus)
            except Exception as e:
                logging.warning(f"Backend {backend.name} failed to collect GPU data: {e}")
                continue
        
        return all_gpus
    
    def cleanup(self) -> None:
        """Clean up all backends."""
        for backend in self._initialized_backends:
            try:
                backend.cleanup()
                logging.debug(f"Cleaned up backend: {backend.name}")
            except Exception as e:
                logging.debug(f"Error cleaning up {backend.name} backend: {e}")
    
    def get_available_backends(self) -> List[str]:
        """Get list of available backend names.
        
        Returns:
            List of backend names that are registered.
        """
        return [backend.name for backend in self._backends]
    
    def get_initialized_backends(self) -> List[str]:
        """Get list of initialized backend names.
        
        Returns:
            List of backend names that are initialized and active.
        """
        return [backend.name for backend in self._initialized_backends]


# Singleton instance for easy access
_backend_manager: BackendManager = None


def get_backend_manager() -> BackendManager:
    """Get the singleton BackendManager instance."""
    global _backend_manager
    if _backend_manager is None:
        _backend_manager = BackendManager()
    return _backend_manager
