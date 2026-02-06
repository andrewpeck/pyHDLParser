# -*- coding: utf-8 -*-
"""Pytest configuration and fixtures"""

import pytest
import tempfile
import os


@pytest.fixture
def temp_verilog_file():
    """Create a temporary Verilog file for testing"""
    def _create_file(content):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.v', delete=False) as f:
            f.write(content)
            temp_path = f.name
        return temp_path

    yield _create_file


@pytest.fixture
def temp_vhdl_file():
    """Create a temporary VHDL file for testing"""
    def _create_file(content):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.vhd', delete=False) as f:
            f.write(content)
            temp_path = f.name
        return temp_path

    yield _create_file
