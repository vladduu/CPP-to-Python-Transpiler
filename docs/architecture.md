# Architecture

The project is a source-to-source compiler that translates a supported subset of C++ into readable Python. It uses explicit lexical analysis, parsing, an abstract syntax tree, and code generation rather than regular-expression replacement.

## Processing Pipeline

```text
C++ source file
      |
      v
Lexer -> token sequence -> Parser -> AST -> CodeGenerator -> Python source
```

The command-line entry point coordinates the complete pipeline:

```python
tokens = Lexer(source).tokenize()
syntax_tree = Parser(tokens).parse()
python_code = CodeGenerator().generate(syntax_tree)
```

## Components

### Command-Line Entry Point

`src/main.py` provides the public application interface.

- `transpile(source)` translates C++ source text and returns Python source text.
- `transpile_file(source_path, output_path)` reads an input file and optionally writes the result.
- `main()` parses command-line arguments.

Example:

```powershell
python -m src.main examples/cpp/basic.cpp -o examples/python/basic.py
```

When no output path is supplied, the generated Python code is printed to standard output.

### Compiler Frontend

The frontend is located in `src/frontend/`.

#### Tokens

`tokens.py` defines:

- The `TokenType` enumeration.
- The `Token` data structure.
- Supported keywords, operators, separators, and boolean literals.

Each token stores its text value together with a one-based source line and column.

#### Lexer

`lexer.py` scans the source from left to right and produces tokens for:

- Keywords and identifiers
- Integer and floating-point literals
- String and boolean literals
- Operators and separators
- Single-line comments
- End of file

The lexer normalizes line endings, ignores whitespace and valid include directives, and reports invalid input through `LexerError`.

#### Parser

`parser.py` implements a recursive-descent parser. It consumes the token sequence and builds nodes defined in `src/ast_nodes.py`.

Expression precedence is implemented through separate parsing levels:

```text
logical OR
logical AND
equality
comparison
addition and subtraction
multiplication, division, and modulo
unary operators
function calls and member access
primary expressions
```

The parser also handles declarations, statements, functions, classes, constructors, inheritance, input, output, and comments. Invalid syntax is reported through `ParserError` using the current token location.

### Shared AST Contract

`src/ast_nodes.py` is the interface between the frontend and backend. The parser creates these nodes, and the code generator consumes them.

The AST is organized into:

- Base nodes: `ASTNode`, `Expression`, and `Statement`
- Program structure: `Program` and `Block`
- Expressions: `Literal`, `Identifier`, `BinaryOp`, `UnaryOp`, `FunctionCall`, `MemberAccess`, `ObjectCreation`, and `This`
- Statements: declarations, assignments, updates, control flow, return, input, output, and comments
- OOP nodes: `ClassDec`, `ConstructorDec`, `ConstructorInit`, and `Parameter`

Using a formal AST keeps parsing separate from output formatting and prevents direct source-to-source string substitution.

### Compiler Backend

The backend is located in `src/backend/code_generator.py`.

`CodeGenerator.generate(node)` uses dynamic dispatch based on the AST node class. For example, a `BinaryOp` is handled by `_generate_BinaryOp`, while a `ClassDec` is handled by `_generate_ClassDec`.

The generator maintains context for:

- Current indentation level
- `for` loop updates needed before `continue`
- Class fields, methods, and base classes
- Function parameters and local variables
- Declared variable types used for input conversion

Important translations include:

| C++ construct | Python output |
| --- | --- |
| `true`, `false` | `True`, `False` |
| `&&`, `||`, `!` | `and`, `or`, `not` |
| `x++`, `x--` | `x += 1`, `x -= 1` |
| `for (...)` | initialization plus `while` |
| `this` | `self` |
| constructor | `__init__` |
| base constructor | `super().__init__(...)` |
| `cout` | `print(...)` |
| `cin` | typed `input()` conversion |
| `// comment` | `# comment` |

Generated blocks use four-space indentation. Empty blocks generate `pass`. A C++ `main` function also causes the standard Python entry guard to be generated.

## Error Flow

```text
Invalid character or literal
    -> LexerError(line, column, message)

Invalid token sequence
    -> ParserError(line, column, message)

Unsupported AST node or invalid backend state
    -> TypeError or ValueError
```

Lexer and parser errors inherit from `TranspilerError` and preserve their source position for meaningful diagnostics.

## File and Module Flow

```text
src/main.py
  |-- src/frontend/lexer.py
  |     |-- src/frontend/tokens.py
  |     `-- src/frontend/errors.py
  |-- src/frontend/parser.py
  |     |-- src/frontend/tokens.py
  |     |-- src/frontend/errors.py
  |     `-- src/ast_nodes.py
  `-- src/backend/code_generator.py
        `-- src/ast_nodes.py
```

This dependency direction prevents the frontend from depending on backend implementation details and keeps the AST as the only shared translation contract.

## Testing Strategy

The project uses four test layers:

- `tests/test_lexer.py` verifies tokenization, positions, literals, comments, includes, and lexical errors.
- `tests/test_parser.py` verifies precedence, AST construction, statements, functions, OOP constructs, and syntax errors.
- `tests/test_generator.py` verifies Python output for individual AST structures.
- `tests/test_integration.py` runs complete C++ programs through every stage, compiles the generated Python, executes it, and checks the result.

The test suite can be run with:

```powershell
python -m pytest
```

## Collaboration Model

The compiler frontend and backend were developed independently on separate branches. `src/ast_nodes.py` served as the agreed interface between both parts. Integration was performed on a dedicated branch before the complete pipeline was merged into `main`.

This structure allowed lexer and parser work to proceed independently from code generation while unit tests validated each component in isolation.

## Design Decisions and Limitations

- The parser is handwritten recursive descent to make grammar and precedence explicit.
- The AST uses Python dataclasses for concise structural nodes and reliable equality in tests.
- C++ types are not emitted as Python annotations, but selected type information is retained for input conversion.
- Access modifiers are parsed but not enforced because Python has no equivalent access-control mechanism.
- `for` loops are lowered to `while` loops because the supported C++ form does not map directly to Python `range` in every case.
- The implementation targets a documented C++ subset. Unsupported features are rejected instead of being approximated through unsafe text replacement.

The formal supported syntax and complete list of limitations are documented in [`grammar.md`](grammar.md).
