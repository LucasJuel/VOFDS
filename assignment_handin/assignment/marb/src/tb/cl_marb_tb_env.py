from asyncio import Queue

import cocotb
from pyuvm import ConfigDB, uvm_env

from cl_marb_ref_model import cl_marb_ref_model
from cl_marb_scb import cl_marb_scb
from cl_marb_mif_crc_connector import cl_marb_mif_crc_connector

from cl_marb_tb_reg_model import cl_marb_tb_reg_model
from cl_marb_timing_checker import cl_marb_timing_checker
from cl_marb_tb_virtual_sequencer import cl_marb_tb_virtual_sequencer
from uvc.apb import cl_apb_agent, if_apb_assert_check
from uvc.sdt import cl_sdt_agent, if_sdt_assert_check
from uvc.ssdt import cl_ssdt_agent, if_ssdt_assert_check


class cl_marb_tb_env(uvm_env):
    def __init__(self, name, parent):
        super().__init__(name, parent)

        # Configuration object handle
        self.cfg = None

        # Virtual sequencer
        self.virtual_sequencer = None

        self.reg_model = None

        self.ref_model = None
        self.scb = None
        self.mif_crc_connector = None
        self.apb_agent = None
        self.sdt_cif0_agent = None
        self.sdt_cif1_agent = None
        self.sdt_cif2_agent = None
        self.sdt_mif_agent = None
        self.ssdt_crc_agent = None

        self.timing_checker = None

    def build_phase(self):
        self.logger.info("Start build_phase() -> MARB env")
        super().build_phase()

        # Get the configuration object
        self.cfg = ConfigDB().get(
            context    = self,
            inst_name  = "",
            field_name = "cfg",
        )

        ConfigDB().set(
            context    = self, 
            inst_name  = "ref_model",
            field_name = "cfg",
            value      = self.cfg
        )
        self.ref_model = cl_marb_ref_model.create(name="ref_model", parent=self)


        ConfigDB().set(
            context    = self,
            inst_name  = "scb",
            field_name = "cfg",
            value      = self.cfg
        )
        self.scb = cl_marb_scb.create(name="scb", parent=self)

        ConfigDB().set(
            context    = self,
            inst_name  = "mif_crc_connector",
            field_name = "cfg",
            value      = self.cfg
        )
        self.mif_crc_connector = cl_marb_mif_crc_connector.create(name="mif_crc_connector", parent=self)


        # Create virtual_sequencer and pass handler to cfg
        ConfigDB().set(
            context    = self,
            inst_name  = "virtual_sequencer",
            field_name = "cfg",
            value      = self.cfg,
        )
        self.virtual_sequencer = cl_marb_tb_virtual_sequencer.create(
            name   = "virtual_sequencer",
            parent = self,
        )
        self.reg_model = cl_marb_tb_reg_model.create("reg_model")


        # Instantiate the APB UVC and pass handler to cfg
        ConfigDB().set(
            context    = self,
            inst_name  = "apb_agent",
            field_name = "cfg",
            value      = self.cfg.apb_cfg,
        )
        self.apb_agent = cl_apb_agent.create(
            parent = self,
            name = "apb_agent",
        )

        # Instantiate SDT UVCs
        ConfigDB().set(self, "sdt_cif0_agent.driver", "rd_data_queue", Queue())
        ConfigDB().set(self, "sdt_cif0_agent.driver", "wr_data_queue", Queue())
        ConfigDB().set(self, "sdt_cif0_agent", "cfg", self.cfg.sdt_cif0_cfg)
        self.sdt_cif0_agent = cl_sdt_agent.create(parent=self, name="sdt_cif0_agent")

        ConfigDB().set(self, "sdt_cif1_agent.driver", "rd_data_queue", Queue())
        ConfigDB().set(self, "sdt_cif1_agent.driver", "wr_data_queue", Queue())
        ConfigDB().set(self, "sdt_cif1_agent", "cfg", self.cfg.sdt_cif1_cfg)
        self.sdt_cif1_agent = cl_sdt_agent.create(parent=self, name="sdt_cif1_agent")

        ConfigDB().set(self, "sdt_cif2_agent.driver", "rd_data_queue", Queue())
        ConfigDB().set(self, "sdt_cif2_agent.driver", "wr_data_queue", Queue())
        ConfigDB().set(self, "sdt_cif2_agent", "cfg", self.cfg.sdt_cif2_cfg)
        self.sdt_cif2_agent = cl_sdt_agent.create(parent=self, name="sdt_cif2_agent")

        ConfigDB().set(self, "sdt_mif_agent.driver", "rd_data_queue", Queue())
        ConfigDB().set(self, "sdt_mif_agent.driver", "wr_data_queue", Queue())
        ConfigDB().set(self, "sdt_mif_agent", "cfg", self.cfg.sdt_mif_cfg)
        self.sdt_mif_agent = cl_sdt_agent.create(parent=self, name="sdt_mif_agent")

        # Instantiate SSDT UVC
        ConfigDB().set(self, "ssdt_crc_agent", "cfg", self.cfg.ssdt_crc_cfg)
        self.ssdt_crc_agent = cl_ssdt_agent.create(parent=self, name="ssdt_crc_agent")

        # Assertions checkers

        self.assert_check_apb = if_apb_assert_check(
            vif = self.cfg.apb_cfg.vif,
        )
        self.assert_check_apb.cfg = self.cfg.apb_cfg

        self.assert_check_ssdt = if_ssdt_assert_check(vif=self.cfg.ssdt_crc_cfg.vif)

        self.assert_check_sdt_cif0 = if_sdt_assert_check(vif=self.cfg.sdt_cif0_cfg.vif, name ="sdt_cif0")
        self.assert_check_sdt_cif1 = if_sdt_assert_check(vif=self.cfg.sdt_cif1_cfg.vif, name ="sdt_cif1")
        self.assert_check_sdt_cif2 = if_sdt_assert_check(vif=self.cfg.sdt_cif2_cfg.vif, name ="sdt_cif2")
        self.assert_check_sdt_mif = if_sdt_assert_check(vif=self.cfg.sdt_mif_cfg.vif, name ="sdt_mif")


        self.timing_checker = cl_marb_timing_checker(cif0_if=self.cfg.sdt_cif0_cfg.vif
                                                     , cif1_if=self.cfg.sdt_cif1_cfg.vif
                                                     , cif2_if=self.cfg.sdt_cif2_cfg.vif
                                                     , mif_if=self.cfg.sdt_mif_cfg.vif
                                                     , reg_conf= self.reg_model)

        self.logger.info("End build_phase() -> MARB env")

    def connect_phase(self):
        self.logger.info("Start connect_phase() -> MARB env")
        super().connect_phase()

        self.virtual_sequencer.apb_agent_sequencer = self.apb_agent.sequencer
        self.virtual_sequencer.reg_model = self.reg_model


        self.virtual_sequencer.sdt_producer0_agent_sequencer = self.sdt_cif0_agent.sequencer
        self.virtual_sequencer.sdt_producer1_agent_sequencer = self.sdt_cif1_agent.sequencer
        self.virtual_sequencer.sdt_producer2_agent_sequencer = self.sdt_cif2_agent.sequencer
        self.virtual_sequencer.sdt_consumer_agent_sequencer  = self.sdt_mif_agent.sequencer

        # Add connections for reference model
        self.sdt_cif0_agent.ap.connect(self.ref_model.cif_fifo.analysis_export)
        self.sdt_cif1_agent.ap.connect(self.ref_model.cif_fifo.analysis_export)
        self.sdt_cif2_agent.ap.connect(self.ref_model.cif_fifo.analysis_export)
        self.ref_model.ap.connect(self.scb.ref_fifo.analysis_export)

        self.sdt_mif_agent.ap.connect(self.mif_crc_connector.mif_fifo.analysis_export)
        self.ssdt_crc_agent.ap.connect(self.mif_crc_connector.crc_fifo.analysis_export)
        self.mif_crc_connector.ap.connect(self.scb.consumer_fifo.analysis_export)

        self.logger.info("End connect_phase() -> MARB env")

    async def run_phase(self):

        # Start APB IF assertion checker
        cocotb.start_soon(self.assert_check_apb.check_assertions())
        cocotb.start_soon(self.assert_check_ssdt.check_assertions())
        cocotb.start_soon(self.assert_check_sdt_cif0.check_assertions())
        cocotb.start_soon(self.assert_check_sdt_cif1.check_assertions())
        cocotb.start_soon(self.assert_check_sdt_cif2.check_assertions())
        cocotb.start_soon(self.assert_check_sdt_mif.check_assertions())

        cocotb.start_soon(self.timing_checker.check_assertions())

    def check_phase(self):
        assert self.assert_check_apb.passed, "APB IF assertions failed"
        assert self.assert_check_ssdt.passed, "SSDT IF assertions failed"
        assert self.timing_checker.passed, "Timing Checker IF assertions failed"

        assert self.assert_check_sdt_cif0.passed, "SDT CIF0 IF assertions failed"
        assert self.assert_check_sdt_cif1.passed, "SDT CIF1 IF assertions failed"
        assert self.assert_check_sdt_cif2.passed, "SDT CIF2 IF assertions failed"
        assert self.assert_check_sdt_mif.passed, "SDT MIF IF assertions failed"
