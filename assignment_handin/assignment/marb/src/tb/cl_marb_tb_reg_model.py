from pyuvm import uvm_object


class cl_marb_tb_reg_model(uvm_object):
    def __init__(self, name = "cl_marb_tb_reg_model"):
        super().__init__(name)

        self.enable = 0
        self.mode = 0
        self.prio0 = 0
        self.prio1 = 0
        self.prio2 = 0
