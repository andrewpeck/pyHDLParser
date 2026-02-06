# -*- coding: utf-8 -*-
"""Integration tests with real-world HDL examples"""

from hdlparse.verilog_parser import VerilogModule
from hdlparse.verilog_parser import parse_verilog
from hdlparse.vhdl_parser import VhdlComponent
from hdlparse.vhdl_parser import VhdlEntity
from hdlparse.vhdl_parser import VhdlFunction
from hdlparse.vhdl_parser import parse_vhdl


class TestVerilogIntegration:
    """Integration tests for Verilog parser with realistic examples"""

    def test_alu_module(self):
        """Test parsing a complete ALU module"""
        code = """
        module alu #(
            parameter WIDTH = 32
        )(
            input wire clk,
            input wire reset,
            input wire [WIDTH-1:0] operand_a,
            input wire [WIDTH-1:0] operand_b,
            input wire [3:0] operation,
            output reg [WIDTH-1:0] result,
            output reg zero_flag,
            output reg overflow_flag
        );
        endmodule
        """
        objects = parse_verilog(code)
        assert len(objects) == 1

        alu = objects[0]
        assert alu.name == 'alu'
        assert len(alu.generics) == 1
        assert alu.generics[0].name == 'WIDTH'

        ports = list(alu.ports)
        assert len(ports) == 8
        assert any(p.name == 'operand_a' for p in ports)
        assert any(p.name == 'result' for p in ports)

    def test_fifo_module(self):
        """Test parsing a FIFO module"""
        code = """
        module fifo #(
            parameter DATA_WIDTH = 8,
            parameter DEPTH = 16
        )(
            input wire clk,
            input wire rst_n,
            input wire wr_en,
            input wire rd_en,
            input wire [DATA_WIDTH-1:0] data_in,
            output wire [DATA_WIDTH-1:0] data_out,
            output wire full,
            output wire empty
        );
        endmodule
        """
        objects = parse_verilog(code)
        fifo = objects[0]

        assert fifo.name == 'fifo'
        assert len(fifo.generics) == 2
        ports = list(fifo.ports)
        assert any(p.name == 'full' for p in ports)
        assert any(p.name == 'empty' for p in ports)

    def test_state_machine_module(self):
        """Test parsing a state machine module"""
        code = """
        //## State machine controller
        module fsm_controller(
            //## System clock
            input wire clk,
            //## Active low reset
            input wire rst_n,
            input wire start,
            input wire done,
            output reg [2:0] state,
            output reg busy
        );
        endmodule
        """
        objects = parse_verilog(code)
        fsm = objects[0]

        assert fsm.name == 'fsm_controller'
        assert len(fsm.desc) > 0
        assert 'State machine' in fsm.desc[0]

    def test_multiple_modules_in_file(self):
        """Test parsing file with multiple interconnected modules"""
        code = """
        module top_module(
            input wire clk,
            input wire reset,
            output wire [7:0] data_out
        );
        endmodule

        module sub_module(
            input wire clk,
            input wire [7:0] data_in,
            output wire valid
        );
        endmodule
        """
        objects = parse_verilog(code)

        assert len(objects) == 2
        assert objects[0].name == 'top_module'
        assert objects[1].name == 'sub_module'


class TestVhdlIntegration:
    """Integration tests for VHDL parser with realistic examples"""

    def test_counter_entity(self):
        """Test parsing a complete counter entity"""
        code = """
        entity counter is
            generic (
                WIDTH : integer := 8
            );
            port (
                clk : in std_logic;
                reset : in std_logic;
                enable : in std_logic;
                count : out std_logic_vector(WIDTH-1 downto 0);
                overflow : out std_logic
            );
        end counter;
        """
        objects = parse_vhdl(code)
        entities = [o for o in objects if isinstance(o, VhdlEntity)]

        assert len(entities) == 1
        counter = entities[0]
        assert counter.name == 'counter'
        assert len(counter.generics) == 1
        assert len(counter.ports) == 5

    def test_uart_entity(self):
        """Test parsing a UART entity"""
        code = """
        entity uart_tx is
            generic (
                CLK_FREQ : integer := 50_000_000;
                BAUD_RATE : integer := 115200
            );
            port (
                clk : in std_logic;
                rst : in std_logic;
                tx_start : in std_logic;
                tx_data : in std_logic_vector(7 downto 0);
                tx : out std_logic;
                tx_busy : out std_logic
            );
        end uart_tx;
        """
        objects = parse_vhdl(code)
        entities = [o for o in objects if isinstance(o, VhdlEntity)]

        uart = entities[0]
        assert uart.name == 'uart_tx'
        assert len(uart.generics) == 2
        assert len(uart.ports) == 6

    def test_package_with_multiple_items(self):
        """Test parsing a package with functions, types, and constants"""
        code = """
        package math_utils is
            constant PI : real;
            constant E : real;

            type complex is record
                real_part : real;
                imag_part : real;
            end record;

            function add_complex(a : complex; b : complex) return complex;

            function magnitude(c : complex) return real;

            procedure normalize(signal c : inout complex);
        end package;
        """
        objects = parse_vhdl(code)

        # Should have package, constants, type, functions, and procedure
        assert len(objects) >= 3

        # Check for functions
        functions = [o for o in objects if isinstance(o, VhdlFunction)]
        assert len(functions) >= 2

    def test_memory_controller_entity(self):
        """Test parsing a complex memory controller entity"""
        code = """
        entity memory_controller is
            generic (
                ADDR_WIDTH : integer := 16;
                DATA_WIDTH : integer := 32;
                BURST_LEN : integer := 8
            );
            port (
                clk : in std_logic;
                rst_n : in std_logic;
                addr : in std_logic_vector(ADDR_WIDTH-1 downto 0);
                data_in : in std_logic_vector(DATA_WIDTH-1 downto 0);
                data_out : out std_logic_vector(DATA_WIDTH-1 downto 0);
                rd_en : in std_logic;
                wr_en : in std_logic;
                ready : out std_logic;
                valid : out std_logic;
                mem_bus : inout std_logic_vector(DATA_WIDTH-1 downto 0)
            );
        end memory_controller;
        """
        objects = parse_vhdl(code)
        entities = [o for o in objects if isinstance(o, VhdlEntity)]

        mem_ctrl = entities[0]
        assert mem_ctrl.name == 'memory_controller'
        assert len(mem_ctrl.generics) == 3
        assert len(mem_ctrl.ports) == 10

        # Check for inout port
        inout_ports = [p for p in mem_ctrl.ports if p.mode == 'inout']
        assert len(inout_ports) == 1

    def test_component_in_package(self):
        """Test parsing component declaration in package"""
        code = """
        package component_pkg is
            component adder is
                generic (
                    N : integer := 8
                );
                port (
                    a : in std_logic_vector(N-1 downto 0);
                    b : in std_logic_vector(N-1 downto 0);
                    sum : out std_logic_vector(N downto 0)
                );
            end component;
        end package;
        """
        objects = parse_vhdl(code)
        components = [o for o in objects if isinstance(o, VhdlComponent)]

        assert len(components) == 1
        adder = components[0]
        assert adder.name == 'adder'
        assert len(adder.generics) == 1
        assert len(adder.ports) == 3

    def test_spi_master_entity(self):
        """Test parsing SPI master entity"""
        code = """
        entity spi_master is
            generic (
                CPOL : std_logic := '0';
                CPHA : std_logic := '0';
                CLK_DIV : integer := 4
            );
            port (
                clk : in std_logic;
                rst : in std_logic;
                mosi : out std_logic;
                miso : in std_logic;
                sclk : out std_logic;
                ss_n : out std_logic_vector(3 downto 0);
                tx_data : in std_logic_vector(7 downto 0);
                rx_data : out std_logic_vector(7 downto 0);
                tx_valid : in std_logic;
                rx_valid : out std_logic;
                busy : out std_logic
            );
        end spi_master;
        """
        objects = parse_vhdl(code)
        entities = [o for o in objects if isinstance(o, VhdlEntity)]

        spi = entities[0]
        assert spi.name == 'spi_master'
        assert len(spi.generics) == 3
        assert len(spi.ports) == 11


class TestMixedIntegration:
    """Test cases that verify both parsers work correctly"""

    def test_verilog_and_vhdl_independence(self):
        """Verify Verilog and VHDL parsers don't interfere"""
        verilog_code = 'module test(input wire a); endmodule'
        vhdl_code = 'entity test is port (a : in std_logic); end test;'

        v_objects = parse_verilog(verilog_code)
        vhdl_objects = parse_vhdl(vhdl_code)

        assert len(v_objects) == 1
        assert len(vhdl_objects) == 1
        assert isinstance(v_objects[0], VerilogModule)
        assert isinstance(vhdl_objects[0], VhdlEntity)

    def test_empty_code(self):
        """Test parsing empty or whitespace-only code"""
        assert parse_verilog('') == []
        assert parse_verilog('   \n\n   ') == []
        assert parse_vhdl('') == []
        assert parse_vhdl('   \n\n   ') == []

    def test_comment_only_code(self):
        """Test parsing code with only comments"""
        verilog_comments = """
        // This is a comment
        /* This is a block comment */
        """
        vhdl_comments = """
        -- This is a comment
        /* This is a block comment */
        """

        assert parse_verilog(verilog_comments) == []
        assert parse_vhdl(vhdl_comments) == []
