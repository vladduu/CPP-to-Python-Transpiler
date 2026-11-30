# C++ to Python Transpiler

A source-to-source compiler that translates a supported subset of object-oriented C++ into readable Python code.

The project uses a complete compiler pipeline instead of direct text replacement:

```text
C++ source -> Lexer -> Tokens -> Parser -> AST -> Code generator -> Python source
```

## Features

- Variable declarations, assignments, and update operators
- Integer, float, string, and boolean literals
- Arithmetic, comparison, and logical expressions
- Correct operator precedence and parentheses
- `if`, `else if`, `else`, `while`, and `for` statements
- `break`, `continue`, and `return` statements
- Functions with parameters and return values
- Classes, fields, constructors, inheritance, and object creation
- Member access and method calls
- `cin`, `cout`, and `endl`
- Single-line comments
- Lexical and syntax errors with line and column information
- Command-line translation from `.cpp` files to `.py` files

## Requirements

- Python 3.10 or newer
- `pytest` for running the test suite

## Setup

From the repository root, create a virtual environment and install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Usage

Translate a C++ file and write the generated Python code to another file:

```powershell
python -m src.main examples/cpp/basic.cpp -o examples/python/basic.py
```

Run the generated program:

```powershell
python examples/python/basic.py
```

To display the generated Python code directly in the terminal, omit the output option:

```powershell
python -m src.main examples/cpp/basic.cpp
```

### Example

Input C++:

```cpp
#include <iostream>
using namespace std;

int main() {
    int x = 5;
    cout << "Value: " << x << endl;
    return 0;
}
```

Generated Python:

```python
def main():
    x = 5
    print("Value: ", x, sep="")
    return 0

if __name__ == "__main__":
    main()
```

## Testing

Run the complete test suite:

```powershell
python -m pytest
```

Run only the end-to-end integration tests:

```powershell
python -m pytest tests/test_integration.py -v
```

The test suite covers lexical analysis, parsing, AST generation, Python code generation, error reporting, and complete C++ to Python transpilation.

## Project Structure

```text
CPP-to-Python-Transpiler/
|-- src/
|   |-- frontend/
|   |   |-- tokens.py
|   |   |-- lexer.py
|   |   |-- parser.py
|   |   `-- errors.py
|   |-- backend/
|   |   `-- code_generator.py
|   |-- ast_nodes.py
|   `-- main.py
|-- tests/
|   |-- test_lexer.py
|   |-- test_parser.py
|   |-- test_generator.py
|   `-- test_integration.py
|-- examples/
|   |-- cpp/
|   `-- python/
|-- docs/
|   |-- grammar.md
|   `-- architecture.md
|-- requirements.txt
`-- README.md
```

## Architecture

- `src/frontend/tokens.py` defines token types and token metadata.
- `src/frontend/lexer.py` converts C++ source text into tokens.
- `src/frontend/parser.py` builds the abstract syntax tree.
- `src/ast_nodes.py` defines the shared AST contract.
- `src/backend/code_generator.py` converts the AST into Python code.
- `src/main.py` connects the stages and provides the command-line interface.

More details are available in [`docs/architecture.md`](docs/architecture.md).

## Supported C++ Subset

The transpiler intentionally supports a limited, documented subset of C++. It does not currently support features such as:

- General pointers and references
- Arrays
- Templates
- Function or constructor overloading
- STL containers and algorithms
- Multiple inheritance
- Preprocessor macros
- Header files other than ignored `#include` directives

See [`docs/grammar.md`](docs/grammar.md) for the formal grammar and additional details.

## Contributions

The compiler frontend and backend were developed on separate branches and integrated through the shared AST structure. The final project documentation contains the detailed contribution statement and the required AI usage statement.
