""" SDT interface assertions wrapper. Made by adapting the similar sSDT interface"""

import cocotb
from cocotb.triggers import ReadOnly, RisingEdge


class if_sdt_assert_check:

    def __init__(self,vif = None, name = "if_sdt_assert_check"):

        self.name  = name

        self.vif = vif

        # Set as false if any assertion fail
        self.passed = True


    async def check_assertions(self):
        # await reset to have a valid value
        while not self.vif.rst.value.is_resolvable:
            await RisingEdge(self.vif.clk)
            await ReadOnly()

        # await deactivation of reset
        while self.vif.rst.value == 1:
            await RisingEdge(self.vif.clk)
            await ReadOnly()

        as_read_write_exclusion = cocotb.start_soon(self.read_write_exclusion())
        as_addr_validity = cocotb.start_soon(self.addr_validity())
        as_valid_data = cocotb.start_soon(self.valid_data())

        # detecting synchronous reset
        while self.vif.rst.value == 0:
            await RisingEdge(self.vif.clk)
            await ReadOnly()

        as_read_write_exclusion.kill()
        as_addr_validity.kill()
        as_valid_data.kill()

    # Cannot read and write at the same time: 
    # If rd = 1 then wr != 1.
    # NOTE: Check is sync to the clock
    async def read_write_exclusion(self):
        while True:
            await RisingEdge(self.vif.clk)
            await ReadOnly()

            try:
                if (self.vif.rd.value) == 1:
                    assert (self.vif.wr.value) != 1, \
                        f"{self.name}: When rd, wr was {self.vif.wr.value}"
            except AssertionError as msg:
                self.passed = False
                print(msg)

    # Addr needs to be valid while read or write is high.
    async def addr_validity(self):
        while True:
            await RisingEdge(self.vif.clk)
            await ReadOnly()
            try:
                if (self.vif.wr.value) == 1 or (self.vif.rd.value) == 1:
                    assert self.vif.addr.value.is_resolvable , \
                        f"{self.name}: Addr with value {self.vif.addr.value} was not resolvable during a read/write operation"
            except AssertionError as msg:
                self.passed = False
                print(msg)

    # Write data validity requirement:
    # NOTE: Check is sync to the clock
    # If wr = 1, then wr_data.value must be resolvable.
    async def valid_data(self):
        while True:
            await RisingEdge(self.vif.clk)
            await ReadOnly()

            try:
                if self.vif.wr.value == 1:
                    assert self.vif.wr_data.value.is_resolvable, \
                        f"{self.name}: When wr, wr_data was {self.vif.wr_data.value}"
            except AssertionError as msg:
                self.passed = False
                print(msg)
