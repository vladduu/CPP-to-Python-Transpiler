"""Command-line entry point for the C++ to Python transpiler."""

from argparse import ArgumentParser
from pathlib import Path

from src.backend.code_generator import CodeGenerator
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


def main() -> None:
    arguments = build_argument_parser().parse_args()
    generated_code = transpile_file(arguments.source, arguments.output)
    if arguments.output is None:
        print(generated_code, end="")


if __name__ == "__main__":
    main()
