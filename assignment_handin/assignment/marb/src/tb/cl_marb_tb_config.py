from pyuvm import uvm_object

from uvc.apb import cl_apb_config
from uvc.sdt import cl_sdt_config
from uvc.ssdt import cl_ssdt_config


class cl_marb_tb_config(uvm_object):
    def __init__(self, name = "cl_marb_tb_config"):
        super().__init__(name)

        self.apb_cfg      = cl_apb_config.create("apb_cfg")
        self.sdt_cif0_cfg = cl_sdt_config.create("sdt_cif0_cfg")
        self.sdt_cif1_cfg = cl_sdt_config.create("sdt_cif1_cfg")
        self.sdt_cif2_cfg = cl_sdt_config.create("sdt_cif2_cfg")
        self.sdt_mif_cfg  = cl_sdt_config.create("sdt_mif_cfg")
        self.ssdt_crc_cfg = cl_ssdt_config.create("ssdt_crc_cfg")


        # Delay to avoid a hazard when updating the dynamic priority
        self.dprio_reg_write_delay = 6
