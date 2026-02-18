from .espn import ESPNDataManager

# We proxy the ESPN manager as the "LiveDataManager" for compatibility
class LiveDataManager(ESPNDataManager):
    def __init__(self):
        super().__init__()
