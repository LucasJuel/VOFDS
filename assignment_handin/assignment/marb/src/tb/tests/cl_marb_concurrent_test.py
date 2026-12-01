import pyuvm
import cocotb
from cocotb.triggers import ClockCycles
from cl_marb_tb_base_test import cl_marb_tb_base_test
from uvc.sdt import cl_sdt_single_zd_seq, cl_sdt_consumer_rsp_seq, AccessType
from cl_marb_common import MarbMode

@pyuvm.test()
class cl_marb_concurrent_test(cl_marb_tb_base_test):

    async def run_phase(self):
        self.raise_objection()
        await super().run_phase()  # starts clock, triggers reset

        vseq = self.marb_tb_env.virtual_sequencer

        # Start the MIF consumer (memory responds to DUT)
        cocotb.start_soon(
            cl_sdt_consumer_rsp_seq("mif_rsp").start(vseq.sdt_consumer_agent_sequencer)
        )

        seq0 = cl_sdt_single_zd_seq("seq0")
        seq1 = cl_sdt_single_zd_seq("seq1")
        seq2 = cl_sdt_single_zd_seq("seq2")
        seq0.s_item.access = AccessType.WR
        seq1.s_item.access = AccessType.WR
        seq2.s_item.access = AccessType.WR

        # A different address for each CIF, so we can see which one the MIF is serving in the timing_checker
        seq0.s_item.addr = 0x10
        seq1.s_item.addr = 0x20
        seq2.s_item.addr = 0x30

        # --- Static mode ---
        await vseq.write_ctrl_reg(enabled=True, mode=MarbMode.STATIC)

        # Start all three at the same time, so they request in the same cycle
        task0 = cocotb.start_soon(seq0.start(vseq.sdt_producer0_agent_sequencer))
        task1 = cocotb.start_soon(seq1.start(vseq.sdt_producer1_agent_sequencer))
        task2 = cocotb.start_soon(seq2.start(vseq.sdt_producer2_agent_sequencer))
        await task0
        await task1
        await task2

        # --- Dynamic mode ---
        await vseq.write_ctrl_reg(enabled=False, mode=MarbMode.STATIC)
        await vseq.write_dprio_reg(prio0=10, prio1=50, prio2=200)
        await vseq.write_ctrl_reg(enabled=True, mode=MarbMode.DYNAMIC)
        await ClockCycles(self.dut.clk, 6)

        task0 = cocotb.start_soon(seq0.start(vseq.sdt_producer0_agent_sequencer))
        task1 = cocotb.start_soon(seq1.start(vseq.sdt_producer1_agent_sequencer))
        task2 = cocotb.start_soon(seq2.start(vseq.sdt_producer2_agent_sequencer))
        await task0
        await task1
        await task2

        self.drop_objection()
