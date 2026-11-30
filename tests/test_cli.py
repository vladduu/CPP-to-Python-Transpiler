import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from src.main import main


class TestCommandLineInterface(unittest.TestCase):
    def test_missing_input_file_has_a_clear_error(self):
        error_output = StringIO()

        with redirect_stderr(error_output):
            with self.assertRaises(SystemExit) as context:
                main(["missing.cpp"])

        self.assertEqual(context.exception.code, 2)
        self.assertIn(
            "input file 'missing.cpp' does not exist",
            error_output.getvalue(),
        )
        self.assertNotIn("Traceback", error_output.getvalue())

    def test_syntax_error_has_a_source_location(self):
        with TemporaryDirectory() as temporary_directory:
            source_path = Path(temporary_directory) / "invalid.cpp"
            source_path.write_text(
                "int main() { int value = ; }",
                encoding="utf-8",
            )
            error_output = StringIO()

            with redirect_stderr(error_output):
                exit_code = main([str(source_path)])

        self.assertEqual(exit_code, 1)
        self.assertIn("Syntax error at line 1, column", error_output.getvalue())
        self.assertIn("Expected expression", error_output.getvalue())
        self.assertNotIn("Traceback", error_output.getvalue())

    def test_valid_file_is_transpiled_to_the_requested_output(self):
        with TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory)
            source_path = directory / "program.cpp"
            output_path = directory / "program.py"
            source_path.write_text(
                "int main() { int value = 7; return value; }",
                encoding="utf-8",
            )

            with redirect_stdout(StringIO()):
                exit_code = main([
                    str(source_path),
                    "-o",
                    str(output_path),
                ])

            generated_code = output_path.read_text(encoding="utf-8")

        self.assertEqual(exit_code, 0)
        self.assertIn("def main():", generated_code)
        compile(generated_code, "<generated>", "exec")


if __name__ == "__main__":
    unittest.main()
