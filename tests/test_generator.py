import unittest

from src.ast_nodes import BinaryOp, Identifier, Literal, Program, UnaryOp, VarDec
from src.backend.code_generator import CodeGenerator


class TestCodeGenerator(unittest.TestCase):
    def test_initialized_variable_declaration(self):
        program = Program([VarDec("int", "x", Literal(5))])

        generated_code = CodeGenerator().generate(program)

        self.assertEqual(generated_code, "x = 5\n")

    def test_binary_expression(self):
        expression = BinaryOp(Identifier("x"), "+", Literal(2))

        generated_code = CodeGenerator().generate(expression)

        self.assertEqual(generated_code, "x + 2")

    def test_nested_binary_expression_preserves_grouping(self):
        expression = BinaryOp(
            BinaryOp(Literal(2), "+", Literal(3)),
            "*",
            Literal(4),
        )

        generated_code = CodeGenerator().generate(expression)

        self.assertEqual(generated_code, "(2 + 3) * 4")

    def test_unary_expression(self):
        expression = UnaryOp("!", Identifier("valid"))

        generated_code = CodeGenerator().generate(expression)

        self.assertEqual(generated_code, "not valid")


if __name__ == "__main__":
    unittest.main()
