from pyuvm import uvm_component, uvm_tlm_analysis_fifo, uvm_analysis_port, ConfigDB
from cl_marb_seq_item import cl_marb_seq_item

CRC_POLY = 0x07

def crc8(crc_data, width):
    crc = 0 << 8
    for i in range(width - 1, -1, -1):
        fb = ((crc >> 7) & 1) ^ ((crc_data >> i) & 1)
        crc = (crc << 1) & 0xFF
        if fb:
            crc ^= CRC_POLY
    return crc
        
    

class cl_marb_ref_model(uvm_component):
    """Reference model for the MARB agent"""

    def __init__(self, name="marb_ref_model", parent=None):
        super().__init__(name, parent)
        self.cfg = None
        self.cif_fifo = None 
        self.ap = None

    def build_phase(self):
        super().build_phase()
        self.cfg = ConfigDB().get(self, "", "cfg")
        self.cif_fifo = uvm_tlm_analysis_fifo("cif_fifo", self)
        self.ap = uvm_analysis_port("ap", self)

    async def run_phase(self):
        await super().run_phase()
        addr_w = self.cfg.sdt_mif_cfg.ADDR_WIDTH
        data_w = self.cfg.sdt_mif_cfg.DATA_WIDTH
        while True:
            sdt_item = await self.cif_fifo.get()
            crc_init = (int(sdt_item.addr) << data_w) | int(sdt_item.data)
            crc_size = addr_w + data_w
            marb_item = cl_marb_seq_item(f"{self.get_name()}_{sdt_item.get_name()}", addr_w, data_w)
            marb_item.access = sdt_item.access
            marb_item.addr = sdt_item.addr
            marb_item.data = sdt_item.data
            marb_item.crc = crc8(crc_init, crc_size)
            
            self.ap.write(marb_item)

            # Create marb seq item, set CRC (remember to create function call) and write to AP.
