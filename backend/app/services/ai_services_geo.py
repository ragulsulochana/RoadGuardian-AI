import sys
import os

# Include ai-services/packages/geo-utils in sys.path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "ai-services", "packages", "geo-utils"))

from geo_agent import GeoIntelligenceAgent

__all__ = ["GeoIntelligenceAgent"]
