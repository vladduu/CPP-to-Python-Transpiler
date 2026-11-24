# Architecture

Proposed processing pipeline:

```text
C++ source -> Lexer -> Tokens -> Parser -> AST -> Code generator -> Python code
```

## Frontend — you

`src/frontend/` contains token definitions, the lexer, the parser, and analysis errors.
The lexer will produce tokens, and the parser will build the abstract syntax tree (AST).

## Backend — teammate

`src/backend/code_generator.py` will transform the AST into Python code.
`src/main.py` will connect the stages and provide the application entry point.

## Shared contract

`src/ast_nodes.py` defines the shared structure between the parser and code generator.
Agree on the nodes and their fields before implementing the two components separately.
Document the supported C++ subset in `docs/grammar.md`.

## Testing

- `tests/test_lexer.py`: tokens and lexical errors.
- `tests/test_parser.py`: AST construction and syntax errors.
- `tests/test_generator.py`: Python code generated from the AST.
- `tests/test_integration.py`: the complete transpilation pipeline.

The Python files are currently a scaffold; functionality and tests still need to be implemented.
