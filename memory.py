class Memory:
    """Shared RAM that tracks actual data read/write bus traffic."""

    def __init__(self, size=256):
        self.data = [0] * size
        self.reads = 0
        self.writes = 0

    def read(self, address):
        if address < 0 or address >= len(self.data):
            raise IndexError(f"Memory Read Error: Address {address} out of bounds")
        self.reads += 1
        return self.data[address]

    def write(self, address, value):
        if address < 0 or address >= len(self.data):
            raise IndexError(f"Memory Write Error: Address {address} out of bounds")
        self.writes += 1
        self.data[address] = value

    def reset_counters(self):
        self.reads = 0
        self.writes = 0
