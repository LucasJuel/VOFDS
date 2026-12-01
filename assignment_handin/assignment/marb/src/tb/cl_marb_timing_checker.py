import cocotb
from cocotb.triggers import ReadOnly, RisingEdge
from cocotb.types import LogicArray
from cl_marb_common import MarbMode


class cl_marb_timing_checker:
    def __init__(self, cif0_if = None, cif1_if = None, cif2_if = None, mif_if = None, reg_conf = None, name="cl_marb_timing_checker"):
        self.name = name

        self.cif0_if = cif0_if
        self.cif1_if = cif1_if
        self.cif2_if = cif2_if
        self.mif_if = mif_if

        self.reg_conf = reg_conf

        # Boolean set to false on fails
        self.passed = True

    async def check_assertions(self):
        # Interfaces share the DUT clk and rst
        clk = self.mif_if.clk
        rst = self.mif_if.rst

        # Await reset to have a valid value
        while not rst.value.is_resolvable:
            await RisingEdge(clk)
            await ReadOnly()

        # Await deactivation of reset (active high)
        while rst.value == 1:
            await RisingEdge(clk)
            await ReadOnly()

        single_ack = cocotb.start_soon(self.single_ack())
        prio_vals = cocotb.start_soon(self.priority_values())
        ack_handshake = cocotb.start_soon(self.ack_handshake())

        # Detecting synchronous reset
        while rst.value == 0:
            await RisingEdge(clk)
            await ReadOnly()

        single_ack.kill()
        prio_vals.kill()
        ack_handshake.kill()


    # Arbitration requirement (DR08):
    async def single_ack(self):
        cifs = [self.cif0_if, self.cif1_if, self.cif2_if]

        while True:
            await RisingEdge(self.mif_if.clk)
            await ReadOnly()

            cifs_ack = [cif.ack.value for cif in cifs]

            try:
                assert cifs_ack.count(1) <= 1, \
                    f"DR08: {cifs_ack.count(1)} CIFs were acked in the same cycle"

            except AssertionError as msg:
                self.passed = False
                print(msg)

    # Arbitration requirement (DR09):
    async def priority_values(self):
        cifs = [self.cif0_if, self.cif1_if, self.cif2_if]

        # We keep the previous cycles highs, because when the mif is processing a transaction, the arbiter can begin selecting
        # the next client to be served
        cifs_asked_previous = [cif.rd.value | cif.wr.value for cif in cifs]
        mif_busy_previous = self.mif_if.rd.value | self.mif_if.wr.value

        while True:
            await RisingEdge(self.mif_if.clk)
            await ReadOnly()

            cifs_asked = [cif.rd.value | cif.wr.value for cif in cifs]
            mif_busy =self.mif_if.rd.value | self.mif_if.wr.value

            try:
                # Check if the mif is rdwr now and not last cycle since it stays high for the entire transaction
                if mif_busy and not mif_busy_previous:

                    # The index in prio is the CIF number: prio[0] is CIF0's priority, prio[1] is CIF1's and so on
                    if self.reg_conf.mode == MarbMode.STATIC:
                        prio = [2, 1, 0]
                    else:
                        prio = [self.reg_conf.prio0, self.reg_conf.prio1, self.reg_conf.prio2]

                    order = sorted([0, 1, 2], key=lambda i: prio[i], reverse=True)

                    # The winner is the first CIF in that order that asked
                    winner = -1
                    for i in order:
                        if cifs_asked_previous[i]:
                            winner = i
                            break

                    if winner >= 0:
                        assert self.mif_if.addr.value == cifs[winner].addr.value, \
                            f"DR09: CIF{winner} should be served, but MIF addr was {self.mif_if.addr.value}"

            except AssertionError as msg:
                self.passed = False
                print(msg)

            # Save this cycle for the next one
            cifs_asked_previous = cifs_asked
            mif_busy_previous = mif_busy

    # Arbitration requirement (DR10)
    async def ack_handshake(self):
        cifs = [self.cif0_if, self.cif1_if, self.cif2_if]

        while True:
            await RisingEdge(self.mif_if.clk)
            await ReadOnly()

            cifs_ack = [cif.ack.value for cif in cifs]

            try:
                assert self.mif_if.ack.value == (self.cif0_if.ack.value | self.cif1_if.ack.value | self.cif2_if.ack.value), \
                    f"DR10: MIF ack was {self.mif_if.ack.value}, but the CIFs did not match it"

                # Find the CIF that got the ack, and check that it was requesting
                for i in range(3):
                    if cifs_ack[i] == 1:
                        assert cifs[i].rd.value | cifs[i].wr.value, \
                            f"DR10: CIF{i} got an ack without requesting"

            except AssertionError as msg:
                self.passed = False
                print(msg)


