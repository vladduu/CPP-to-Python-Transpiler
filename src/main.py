"""Command-line entry point for the C++ to Python transpiler."""

from argparse import ArgumentParser
from pathlib import Path
import sys

from src.backend.code_generator import CodeGenerator
from src.frontend.errors import TranspilerError
from src.frontend.lexer import Lexer
from src.frontend.parser import Parser


def transpile(source: str) -> str:
    """Transpile supported C++ source code into Python source code."""
    tokens = Lexer(source).tokenize()
    syntax_tree = Parser(tokens).parse()
    return CodeGenerator().generate(syntax_tree)


def transpile_file(source_path: Path, output_path: Path | None = None) -> str:
    """Transpile a C++ file and optionally write the generated Python code."""
    source = source_path.read_text(encoding="utf-8")
    generated_code = transpile(source)
    if output_path is not None:
        output_path.write_text(generated_code, encoding="utf-8")
    return generated_code


def build_argument_parser() -> ArgumentParser:
    parser = ArgumentParser(description="Transpile a supported C++ subset to Python.")
    parser.add_argument("source", type=Path, help="path to the input C++ file")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="path where the generated Python file will be written",
    )
    return parser


def main(arguments: list[str] | None = None) -> int:
    argument_parser = build_argument_parser()
    parsed_arguments = argument_parser.parse_args(arguments)

    if not parsed_arguments.source.exists():
        argument_parser.error(
            f"input file '{parsed_arguments.source}' does not exist"
        )
    if not parsed_arguments.source.is_file():
        argument_parser.error(
            f"input path '{parsed_arguments.source}' is not a file"
        )
    if (
        parsed_arguments.output is not None
        and not parsed_arguments.output.parent.exists()
    ):
        argument_parser.error(
            f"output directory '{parsed_arguments.output.parent}' does not exist"
        )

    try:
        generated_code = transpile_file(
            parsed_arguments.source,
            parsed_arguments.output,
        )
    except TranspilerError as error:
        print(
            f"{error.errtype} at line {error.line}, column {error.column}: "
            f"{error.message}",
            file=sys.stderr,
        )
        return 1
    except UnicodeDecodeError:
        print(
            f"Error: input file '{parsed_arguments.source}' is not valid UTF-8",
            file=sys.stderr,
        )
        return 1
    except OSError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if parsed_arguments.output is None:
        print(generated_code, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
