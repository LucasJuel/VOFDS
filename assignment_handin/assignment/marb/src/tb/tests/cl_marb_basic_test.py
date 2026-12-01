import pyuvm
import cocotb
from cocotb.triggers import ClockCycles
from cl_marb_tb_base_test import cl_marb_tb_base_test
from uvc.sdt import cl_sdt_single_zd_seq, cl_sdt_consumer_rsp_seq, AccessType
from cl_marb_common import MarbMode

@pyuvm.test()
class cl_marb_basic_test(cl_marb_tb_base_test):

    async def run_phase(self):
        self.raise_objection()
        await super().run_phase()  # starts clock, triggers reset

        vseq = self.marb_tb_env.virtual_sequencer

        # Start the MIF consumer (memory responds to DUT)
        cocotb.start_soon(
            cl_sdt_consumer_rsp_seq("mif_rsp").start(vseq.sdt_consumer_agent_sequencer)
        )

        # --- Static mode ---
        await vseq.write_ctrl_reg(enabled=True, mode=MarbMode.STATIC)

        # Send a write on CIF0
        write_seq = cl_sdt_single_zd_seq("write")
        write_seq.randomize()
        write_seq.s_item.access = AccessType.WR
        await write_seq.start(vseq.sdt_producer0_agent_sequencer)

        # Send a read on CIF0
        read_seq = cl_sdt_single_zd_seq("read")
        read_seq.s_item.access = AccessType.RD
        await read_seq.start(vseq.sdt_producer0_agent_sequencer)

        # Sample the register coverage after stimuli has run
        vseq.covergroup_register.sample(
           vseq.reg_model.enable,
           vseq.reg_model.mode,
           vseq.reg_model.prio0,
           vseq.reg_model.prio1,
           vseq.reg_model.prio2,
        )


        # --- Dynamic mode ---
        await vseq.write_ctrl_reg(enabled=False, mode=MarbMode.STATIC)
        await vseq.write_dprio_reg(prio0=100, prio1=200, prio2=50)
        await vseq.write_ctrl_reg(enabled=True, mode=MarbMode.DYNAMIC)

        # Send a write on CIF1
        await write_seq.start(vseq.sdt_producer1_agent_sequencer)

        # Send a read on CIF1
        await read_seq.start(vseq.sdt_producer1_agent_sequencer)

        # Sample the register coverage after stimuli has run
        vseq.covergroup_register.sample(
           vseq.reg_model.enable,
           vseq.reg_model.mode,
           vseq.reg_model.prio0,
           vseq.reg_model.prio1,
           vseq.reg_model.prio2,
        )

        self.drop_objection()
