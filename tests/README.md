# HDLParse Test Suite

This directory contains comprehensive unit and integration tests for the hdlparse library.

## Test Structure

- `test_verilog_parser.py` - Unit tests for Verilog parser
- `test_vhdl_parser.py` - Unit tests for VHDL parser
- `test_integration.py` - Integration tests with real-world HDL examples
- `conftest.py` - Pytest configuration and shared fixtures

## Running Tests

### Install test dependencies

```bash
pip install -e ".[test]"
```

### Run all tests

```bash
pytest
```

### Run with coverage

```bash
pytest --cov=hdlparse --cov-report=html
```

### Run specific test file

```bash
pytest tests/test_verilog_parser.py
```

### Run specific test

```bash
pytest tests/test_verilog_parser.py::TestVerilogParser::test_simple_module
```

### Run with verbose output

```bash
pytest -v
```

## Test Coverage

The test suite covers:

### Verilog Parser
- Simple and complex module declarations
- Input, output, and inout ports
- Parameters and generics
- Different wire types (wire, reg, tri, triand, etc.)
- Signed ports and parameters
- Array/vector ports
- Metacomments and documentation
- Multiple modules in one file
- File parsing and caching

### VHDL Parser
- Entity declarations
- Component declarations
- Package declarations
- Function and procedure declarations
- Generic parameters
- Port declarations (in, out, inout, buffer modes)
- Array types and ranges
- Type, subtype, and constant declarations
- Metacomments and documentation
- Multiple entities in one file
- File parsing and caching
- Case-insensitive parsing

### Integration Tests
- Real-world module examples (ALU, FIFO, FSM, UART, SPI, etc.)
- Complex multi-port designs
- Memory controllers
- Package components
- Edge cases and error handling

## Writing New Tests

When adding new tests:

1. Follow the existing test structure and naming conventions
2. Use descriptive test names that explain what is being tested
3. Add docstrings to test methods
4. Use pytest fixtures from `conftest.py` when appropriate
5. Test both positive cases (valid input) and edge cases
6. Add integration tests for complex real-world examples
