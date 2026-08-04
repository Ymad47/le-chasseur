"""
Base Hunter class
All hunters must inherit from this
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any

class BaseHunter(ABC):
    """
    Abstract base class for all hunters
    
    Each hunter must implement:
    - name: Hunter identifier
    - validate(): Test connection
    - fetch(): Collect data
    """
    
    name: str = "base"
    
    @abstractmethod
    async def validate(self) -> bool:
        """Test if hunter can connect to source"""
        pass
    
    @abstractmethod
    async def fetch(self) -> List[Dict[str, Any]]:
        """Fetch data from source"""
        pass
