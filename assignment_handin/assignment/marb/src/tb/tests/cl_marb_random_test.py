import pyuvm
import cocotb
import vsc
from cocotb.triggers import ClockCycles
from cl_marb_tb_base_test import cl_marb_tb_base_test
from uvc.sdt import cl_sdt_single_zd_seq, cl_sdt_consumer_rsp_seq, AccessType, cl_sdt_count_seq
from cl_marb_common import MarbMode

@pyuvm.test()
class cl_marb_random_test(cl_marb_tb_base_test):

    async def run_phase(self):
        self.raise_objection()
        await super().run_phase()  # starts clock, triggers reset

        vseq = self.marb_tb_env.virtual_sequencer

        # Start the MIF consumer (memory responds to DUT)
        cocotb.start_soon(
            cl_sdt_consumer_rsp_seq("mif_rsp").start(vseq.sdt_consumer_agent_sequencer)
        )

        await vseq.write_ctrl_reg(enabled=True, mode=MarbMode.STATIC)

        for _ in range(50):
            pkt = Packet()
            pkt.randomize()
            seq = cl_sdt_count_seq("random seq")
            seq.randomize()
            seq.count = seq.count % 10 + 1

            client = {0: vseq.sdt_producer0_agent_sequencer,
                      1: vseq.sdt_producer1_agent_sequencer,
                      2: vseq.sdt_producer2_agent_sequencer}[pkt.client]

            if pkt.apb_mode == 1: # About half the time we want to read, to increase coverage
                await vseq.read_ctrl_reg()
                await vseq.read_dprio_reg()
            else:
                if pkt.mode == MarbMode.STATIC:

                    await vseq.write_ctrl_reg(enabled=True, mode=MarbMode.STATIC)

                else: # Dynamic mode
                    await vseq.write_ctrl_reg(enabled=False, mode=MarbMode.STATIC)
                    await vseq.write_dprio_reg(prio0=pkt.prio0, prio1=pkt.prio1, prio2=pkt.prio2)
                    await vseq.write_ctrl_reg(enabled=True, mode=MarbMode.DYNAMIC)
                
            
            await seq.start(client)
            # Sample the register coverage after stimuli has run
            vseq.covergroup_register.sample(
                    vseq.reg_model.enable,
                    vseq.reg_model.mode,
                    vseq.reg_model.prio0,
                    vseq.reg_model.prio1,
                    vseq.reg_model.prio2,
           )

        self.drop_objection()

@vsc.randobj
class Packet:
    def __init__(self):
        self.mode = vsc.rand_bit_t()
        self.prio0 = vsc.rand_uint8_t()
        self.prio1 = vsc.rand_uint8_t()
        self.prio2 = vsc.rand_uint8_t()
        self.client = vsc.rand_uint8_t()
        self.apb_mode = vsc.rand_bit_t()
        
    @vsc.constraint
    def mode_distribution_constraint(self):
        self.mode.dist = {MarbMode.STATIC: 50, MarbMode.DYNAMIC: 50}

    @vsc.constraint
    def client_distribution_constraint(self):
        self.client.inside(vsc.rangelist(0, 1, 2))
        vsc.dist(self.client, [
            vsc.weight(0, 33),
            vsc.weight(1, 33),
            vsc.weight(2, 34)
        ])

    @vsc.constraint
    def apb_mode_constraint(self):
        self.apb_mode.dist = {0: 50, 1: 50}

    @vsc.constraint
    def prio_distribution_constraint(self):
        # Ensure we have equal distribution of low, med, high prio values
        vsc.dist(self.prio0, [
            vsc.weight((0, 84), 33),   # low
            vsc.weight((85, 169), 33), # med
            vsc.weight((170, 255), 34) # high
        ])
        vsc.dist(self.prio1, [
            vsc.weight((0, 84), 33),   # low
            vsc.weight((85, 169), 33), # med
            vsc.weight((170, 255), 34) # high
        ])
        vsc.dist(self.prio2, [
            vsc.weight((0, 84), 33),   # low
            vsc.weight((85, 169), 33), # med
            vsc.weight((170, 255), 34) # high
        ])
