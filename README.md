# CPP-to-Python-Transpiler

A team project for transpiling a subset of C++ into Python.
This repository contains the initial structure; the lexer, parser, and code generator are not implemented yet.

## Structure

```text
CPP-to-Python-Transpiler/
├── src/
│   ├── frontend/
│   │   ├── __init__.py
│   │   ├── tokens.py
│   │   ├── lexer.py
│   │   ├── parser.py
│   │   └── errors.py
│   ├── backend/
│   │   ├── __init__.py
│   │   └── code_generator.py
│   ├── __init__.py
│   ├── ast_nodes.py
│   └── main.py
├── tests/
│   ├── test_lexer.py
│   ├── test_parser.py
│   ├── test_generator.py
│   └── test_integration.py
├── examples/
│   ├── cpp/
│   └── python/
├── docs/
│   ├── grammar.md
│   └── architecture.md
├── .gitignore
├── requirements.txt
└── README.md
```

The `.gitkeep` files keep the empty example directories in Git.

## Local setup (PowerShell)

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If `.venv` already exists, use it directly and run only the installation command.
Git ignores the virtual environment; each team member creates it locally.

## Responsibilities

| Component | Owner |
| --- | --- |
| Tokens, lexer, parser, errors | You |
| Code generator and entry point | Teammate |
| Lexer and parser tests | You |
| Generator and integration tests | Teammate |
| AST, grammar, documentation, and setup | Both |

See [docs/architecture.md](docs/architecture.md) for details.
Start by agreeing on the supported C++ subset in [docs/grammar.md](docs/grammar.md)
and the AST contract in `src/ast_nodes.py`.

## Testing

After adding the first tests:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

The initial test files contain only descriptions, so pytest will not collect any tests yet.
