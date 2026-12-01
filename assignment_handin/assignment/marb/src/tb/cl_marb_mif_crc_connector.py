from pyuvm import uvm_component, ConfigDB, uvm_tlm_analysis_fifo, uvm_analysis_port
from cl_marb_seq_item import cl_marb_seq_item


class cl_marb_mif_crc_connector(uvm_component):
    def __init__(self, name="marb_mif_crc_connector", parent=None):
        super().__init__(name, parent)
        self.cfg = None
        self.mif_fifo = None
        self.crc_fifo = None
        self.ap = None

    def build_phase(self):
        super().build_phase()
        self.cfg = ConfigDB().get(self, "", "cfg")
        self.mif_fifo = uvm_tlm_analysis_fifo("mif_fifo", self)
        self.crc_fifo = uvm_tlm_analysis_fifo("crc_fifo", self)
        self.ap = uvm_analysis_port("ap", self)

    async def run_phase(self):
        await super().run_phase()
        addr_w = self.cfg.sdt_mif_cfg.ADDR_WIDTH
        data_w = self.cfg.sdt_mif_cfg.DATA_WIDTH
        while True:
            sdt_item = await self.mif_fifo.get()
            crc_item = await self.crc_fifo.get()
            marb_item = cl_marb_seq_item(f"{self.get_name()}_{sdt_item.get_name()}", addr_w, data_w)
            marb_item.access = sdt_item.access
            marb_item.addr = sdt_item.addr
            marb_item.data = sdt_item.data
            marb_item.crc = crc_item.data
            
            self.ap.write(marb_item)