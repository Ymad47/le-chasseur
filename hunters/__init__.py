"""
Le-Chasseur Hunters
Data source collectors
"""

from .gdelt import GDELT
from .wikipedia import Wikipedia
from .base import BaseHunter

__all__ = ['GDELT', 'Wikipedia', 'BaseHunter', 'get_hunters']

def get_hunters():
    """Return dict of all available hunters"""
    return {
        'gdelt': GDELT(),
        'wikipedia': Wikipedia(),
    }
