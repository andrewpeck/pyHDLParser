# -*- coding: utf-8 -*-
"""Unit tests for Verilog parser"""

import os
import tempfile

from hdlparse.verilog_parser import VerilogExtractor
from hdlparse.verilog_parser import VerilogModule
from hdlparse.verilog_parser import VerilogParameter
from hdlparse.verilog_parser import is_verilog
from hdlparse.verilog_parser import parse_verilog
from hdlparse.verilog_parser import parse_verilog_file


class TestVerilogParser:
    """Test cases for Verilog parser"""

    def test_simple_module(self):
        """Test parsing a simple empty module"""
        code = """
        module simple_module;
        endmodule
        """
        objects = parse_verilog(code)
        assert len(objects) == 1
        assert isinstance(objects[0], VerilogModule)
        assert objects[0].name == 'simple_module'
        assert len(objects[0].ports) == 0
        assert len(objects[0].generics) == 0

    def test_module_with_input_ports(self):
        """Test parsing module with input ports"""
        code = """
        module adder(
            input wire clk,
            input wire reset,
            input wire [7:0] a,
            input wire [7:0] b
        );
        endmodule
        """
        objects = parse_verilog(code)
        assert len(objects) == 1
        module = objects[0]
        assert module.name == 'adder'

        ports = list(module.ports)
        assert len(ports) == 4
        assert ports[0].name == 'clk'
        assert ports[0].mode == 'input'
        assert 'wire' in ports[0].data_type

        assert ports[2].name == 'a'
        assert '[7:0]' in ports[2].data_type

    def test_module_with_mixed_ports(self):
        """Test parsing module with input, output, and inout ports"""
        code = """
        module mixed_ports(
            input wire clk,
            output reg [15:0] result,
            inout wire [3:0] data_bus
        );
        endmodule
        """
        objects = parse_verilog(code)
        module = objects[0]

        ports = list(module.ports)
        assert len(ports) == 3

        assert ports[0].mode == 'input'
        assert ports[1].mode == 'output'
        assert ports[1].name == 'result'
        assert 'reg' in ports[1].data_type

        assert ports[2].mode == 'inout'
        assert ports[2].name == 'data_bus'

    def test_module_with_parameters(self):
        """Test parsing module with parameters"""
        code = """
        module parameterized(
            parameter WIDTH = 8,
            parameter signed DEPTH = 16
        )(
            input wire [WIDTH-1:0] data
        );
        endmodule
        """
        objects = parse_verilog(code)
        module = objects[0]

        assert len(module.generics) == 2
        assert module.generics[0].name == 'WIDTH'
        assert module.generics[0].default_value == '8'
        assert module.generics[0].mode == 'in'

        assert module.generics[1].name == 'DEPTH'
        assert 'signed' in module.generics[1].data_type

    def test_module_with_metacomments(self):
        """Test parsing module with metacomments (documentation)"""
        code = """
        //## This is a documented module
        module documented(
            input wire clk,
            //## Clock enable signal
            input wire en
        );
        endmodule
        """
        objects = parse_verilog(code)
        module = objects[0]

        assert len(module.desc) > 0
        assert 'documented module' in module.desc[0]

        # Metacomments for ports are captured differently in Verilog
        # They need to come after the port declaration
        ports = list(module.ports)
        assert len(ports) == 2

    def test_multiple_modules(self):
        """Test parsing file with multiple modules"""
        code = """
        module module1(
            input wire a
        );
        endmodule

        module module2(
            output wire b
        );
        endmodule
        """
        objects = parse_verilog(code)
        assert len(objects) == 2
        assert objects[0].name == 'module1'
        assert objects[1].name == 'module2'

    def test_module_with_reg_ports(self):
        """Test parsing module with reg type ports"""
        code = """
        module reg_module(
            output reg q,
            output reg [3:0] count
        );
        endmodule
        """
        objects = parse_verilog(code)
        module = objects[0]
        ports = list(module.ports)

        assert ports[0].name == 'q'
        assert 'reg' in ports[0].data_type
        assert ports[1].name == 'count'

    def test_module_with_signed_ports(self):
        """Test parsing module with signed ports"""
        code = """
        module signed_module(
            input wire signed [7:0] signed_input,
            output wire signed [15:0] signed_output
        );
        endmodule
        """
        objects = parse_verilog(code)
        module = objects[0]
        ports = list(module.ports)

        assert 'signed' in ports[0].data_type
        assert 'signed' in ports[1].data_type

    def test_module_with_tri_wire_types(self):
        """Test parsing module with tri, triand, trior wire types"""
        code = """
        module tri_module(
            input tri data,
            output tri ctrl,
            inout tri bus
        );
        endmodule
        """
        objects = parse_verilog(code)
        module = objects[0]
        ports = list(module.ports)

        assert len(ports) == 3
        assert 'tri' in ports[0].data_type
        assert 'tri' in ports[1].data_type
        assert 'tri' in ports[2].data_type

    def test_is_verilog_function(self):
        """Test file extension detection for Verilog"""
        assert is_verilog('test.v')
        assert is_verilog('test.vlog')
        assert is_verilog('test.V')
        assert not is_verilog('test.vhd')
        assert not is_verilog('test.txt')

    def test_parse_verilog_file(self):
        """Test parsing Verilog from a file"""
        code = """
        module file_module(
            input wire clk
        );
        endmodule
        """

        with tempfile.NamedTemporaryFile(mode='w', suffix='.v', delete=False) as f:
            f.write(code)
            temp_path = f.name

        try:
            objects = parse_verilog_file(temp_path)
            assert len(objects) == 1
            assert objects[0].name == 'file_module'
        finally:
            os.unlink(temp_path)

    def test_verilog_extractor(self):
        """Test VerilogExtractor utility class"""
        code = """
        module test_module(
            input wire [7:0] data
        );
        endmodule
        """

        extractor = VerilogExtractor()
        objects = extractor.extract_objects_from_source(code)

        assert len(objects) == 1
        assert isinstance(objects[0], VerilogModule)

        # Test type filtering
        modules = extractor.extract_objects_from_source(code, type_filter=VerilogModule)
        assert len(modules) == 1

    def test_verilog_extractor_caching(self):
        """Test that VerilogExtractor caches parsed files"""
        code = """
        module cached_module(input wire a);
        endmodule
        """

        with tempfile.NamedTemporaryFile(mode='w', suffix='.v', delete=False) as f:
            f.write(code)
            temp_path = f.name

        try:
            extractor = VerilogExtractor()

            # First extraction
            objects1 = extractor.extract_objects(temp_path)
            # Second extraction (should use cache)
            objects2 = extractor.extract_objects(temp_path)

            assert objects1 == objects2
            assert temp_path in extractor.object_cache
        finally:
            os.unlink(temp_path)

    def test_is_array_method(self):
        """Test VerilogExtractor.is_array method"""
        extractor = VerilogExtractor()

        assert extractor.is_array('[7:0]')
        assert extractor.is_array('wire [3:0]')
        assert not extractor.is_array('wire')
        assert not extractor.is_array('reg')

    def test_verilog_parameter_repr(self):
        """Test VerilogParameter string representations"""
        param = VerilogParameter('test_param', 'in', 'integer', '10')

        assert param.name == 'test_param'
        assert 'test_param' in str(param)
        assert 'VerilogParameter' in repr(param)

    def test_module_with_parameter_types(self):
        """Test parsing parameters with different types"""
        code = """
        module typed_params(
            parameter integer INT_PARAM = 10,
            parameter real REAL_PARAM = 3.14,
            parameter time TIME_PARAM = 100
        )(
            input wire clk
        );
        endmodule
        """
        objects = parse_verilog(code)
        module = objects[0]

        assert len(module.generics) >= 1
        # Check that type information is captured
        assert any('integer' in g.data_type or 'real' in g.data_type or 'time' in g.data_type for g in module.generics)

    def test_empty_module(self):
        """Test parsing truly empty module"""
        code = 'module empty; endmodule'
        objects = parse_verilog(code)

        assert len(objects) == 1
        assert objects[0].name == 'empty'

    def test_module_sections(self):
        """Test parsing module with section metacomments"""
        code = """
        module sectioned(
            //# {{Section 1}}
            input wire a,
            input wire b,
            //# {{Section 2}}
            output wire c
        );
        endmodule
        """
        objects = parse_verilog(code)
        module = objects[0]

        # Check that sections are captured
        assert len(module.sections) > 0
