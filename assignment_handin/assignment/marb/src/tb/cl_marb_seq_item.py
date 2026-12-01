from uvc.sdt import cl_sdt_seq_item

class cl_marb_seq_item(cl_sdt_seq_item):
    """Base MARB sequence item class"""

    def __init__(self, name = "marb_item", addr_width=1, data_width=1, crc=0):
        super().__init__(name, addr_width, data_width)
        self.crc = crc


    def __eq__(self, other):
        if isinstance(other, cl_marb_seq_item):
            return super().__eq__(other) and self.crc == other.crc
        return False

    def __str__(self) -> str:
            # Defines output string when printing sequence item
            if self.data is None:
                self.data = 0
    
            if self.access == 0:
                return f"{self.get_name()} : access = AccessType.RD, addr = {self.addr}, data = {self.data}, crc = {self.crc}"
            if self.access == 1:
                return f"{self.get_name()} : access = AccessType.WR, addr = {self.addr}, data = {self.data}, crc = {self.crc}"
            msg = f"Unkown access value: {self.access}"
            raise ValueError(msg)