import unittest

from src.ast_nodes import (
    Assignment,
    BinaryOp,
    Block,
    BreakSt,
    ClassDec,
    Comment,
    ContinueSt,
    ConstructorDec,
    ConstructorInit,
    Endl,
    ForSt,
    FunctDec,
    FunctionCall,
    Identifier,
    IfSt,
    InputSt,
    Literal,
    MemberAccess,
    ObjectCreation,
    Parameter,
    PrintSt,
    Program,
    ReturnSt,
    This,
    UnaryOp,
    UpdSt,
    VarDec,
    WhileSt,
)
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

    def test_assignment_and_update_statements(self):
        program = Program([
            Assignment(Identifier("x"), "=", Literal(10)),
            Assignment(Identifier("x"), "+=", Literal(2)),
            UpdSt(Identifier("x"), "++"),
        ])

        generated_code = CodeGenerator().generate(program)

        self.assertEqual(generated_code, "x = 10\nx += 2\nx += 1\n")

    def test_if_else_statement(self):
        statement = IfSt(
            BinaryOp(Identifier("x"), ">", Literal(0)),
            Block([Assignment(Identifier("result"), "=", Literal(True))]),
            Block([Assignment(Identifier("result"), "=", Literal(False))]),
        )

        generated_code = CodeGenerator().generate(statement)

        self.assertEqual(
            generated_code,
            "if x > 0:\n"
            "    result = True\n"
            "else:\n"
            "    result = False\n",
        )

    def test_while_statement(self):
        statement = WhileSt(
            BinaryOp(Identifier("x"), ">", Literal(0)),
            Block([UpdSt(Identifier("x"), "--"), BreakSt()]),
        )

        generated_code = CodeGenerator().generate(statement)

        self.assertEqual(
            generated_code,
            "while x > 0:\n"
            "    x -= 1\n"
            "    break\n",
        )

    def test_for_statement_is_generated_as_while(self):
        statement = ForSt(
            VarDec("int", "i", Literal(0)),
            BinaryOp(Identifier("i"), "<", Literal(3)),
            UpdSt(Identifier("i"), "++"),
            Block([
                Assignment(Identifier("total"), "+=", Identifier("i")),
            ]),
        )

        generated_code = CodeGenerator().generate(statement)

        self.assertEqual(
            generated_code,
            "i = 0\n"
            "while i < 3:\n"
            "    total += i\n"
            "    i += 1\n",
        )

    def test_for_continue_runs_update_first(self):
        statement = ForSt(
            VarDec("int", "i", Literal(0)),
            BinaryOp(Identifier("i"), "<", Literal(3)),
            UpdSt(Identifier("i"), "++"),
            Block([ContinueSt()]),
        )

        generated_code = CodeGenerator().generate(statement)

        self.assertEqual(
            generated_code,
            "i = 0\n"
            "while i < 3:\n"
            "    i += 1\n"
            "    continue\n",
        )

    def test_function_declaration_and_call(self):
        program = Program([
            FunctDec(
                "int",
                "add",
                [Parameter("int", "a"), Parameter("int", "b")],
                Block([
                    ReturnSt(BinaryOp(Identifier("a"), "+", Identifier("b"))),
                ]),
            ),
            VarDec(
                "int",
                "result",
                FunctionCall(Identifier("add"), [Literal(2), Literal(3)]),
            ),
        ])

        generated_code = CodeGenerator().generate(program)

        compile(generated_code, "<generated>", "exec")
        self.assertEqual(
            generated_code,
            "def add(a, b):\n"
            "    return a + b\n"
            "\n"
            "result = add(2, 3)\n",
        )

    def test_main_function_adds_entry_guard(self):
        program = Program([
            FunctDec("int", "main", [], Block([ReturnSt(Literal(0))])),
        ])

        generated_code = CodeGenerator().generate(program)

        compile(generated_code, "<generated>", "exec")
        self.assertEqual(
            generated_code,
            "def main():\n"
            "    return 0\n"
            "\n"
            'if __name__ == "__main__":\n'
            "    main()\n",
        )

    def test_class_constructor_and_method(self):
        program = Program([
            ClassDec(
                "Dog",
                None,
                [
                    VarDec("int", "age"),
                    ConstructorDec(
                        "Dog",
                        [Parameter("int", "age")],
                        Block([]),
                        [ConstructorInit("age", [Identifier("age")])],
                    ),
                    FunctDec(
                        "int",
                        "get_age",
                        [],
                        Block([ReturnSt(Identifier("age"))]),
                    ),
                ],
            ),
            VarDec("Dog", "dog", ObjectCreation("Dog", [Literal(5)])),
        ])

        generated_code = CodeGenerator().generate(program)

        compile(generated_code, "<generated>", "exec")
        namespace = {}
        exec(generated_code, namespace)
        self.assertEqual(namespace["dog"].get_age(), 5)
        self.assertEqual(
            generated_code,
            "class Dog:\n"
            "    def __init__(self, age):\n"
            "        self.age = age\n"
            "\n"
            "    def get_age(self):\n"
            "        return self.age\n"
            "\n"
            "dog = Dog(5)\n",
        )

    def test_inheritance_and_member_access(self):
        program = Program([
            ClassDec(
                "Dog",
                "Animal",
                [
                    VarDec("str", "name"),
                    ConstructorDec(
                        "Dog",
                        [Parameter("int", "age"), Parameter("str", "name")],
                        Block([
                            Assignment(
                                MemberAccess(This(), "name"),
                                "=",
                                Identifier("name"),
                            ),
                        ]),
                        [ConstructorInit("Animal", [Identifier("age")])],
                    ),
                ],
            ),
        ])

        generated_code = CodeGenerator().generate(program)

        compile(generated_code, "<generated>", "exec")
        self.assertEqual(
            generated_code,
            "class Dog(Animal):\n"
            "    def __init__(self, age, name):\n"
            "        super().__init__(age)\n"
            "        self.name = None\n"
            "        self.name = name\n"
            "\n",
        )

    def test_print_statement_with_endl(self):
        program = Program([
            PrintSt([Literal("Result: "), Identifier("x"), Endl()]),
        ])

        generated_code = CodeGenerator().generate(program)

        self.assertEqual(
            generated_code,
            "print('Result: ', x, sep='')\n",
        )

    def test_print_statement_without_endl_preserves_stream_behavior(self):
        program = Program([PrintSt([Literal("Value: "), Identifier("x")])])

        generated_code = CodeGenerator().generate(program)

        self.assertEqual(
            generated_code,
            "print('Value: ', x, sep='', end='')\n",
        )

    def test_input_uses_declared_variable_type(self):
        program = Program([
            VarDec("int", "age"),
            VarDec("string", "name"),
            InputSt([Identifier("age"), Identifier("name")]),
        ])

        generated_code = CodeGenerator().generate(program)

        self.assertEqual(
            generated_code,
            "age = None\n"
            "name = None\n"
            "age = int(input())\n"
            "name = input()\n",
        )

    def test_comment_statement(self):
        program = Program([Comment("read the user's age")])

        generated_code = CodeGenerator().generate(program)

        self.assertEqual(generated_code, "# read the user's age\n")


if __name__ == "__main__":
    unittest.main()
