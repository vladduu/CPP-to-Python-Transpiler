"""Generate Python code from the transpiler's AST."""

from src.ast_nodes import BinaryOp, Identifier, Literal, Program, UnaryOp, VarDec


class CodeGenerator:
    def generate(self, node):
        method_name = f"_generate_{type(node).__name__}"
        method = getattr(self, method_name, None)
        if method is None:
            raise TypeError(f"Unsupported AST node: {type(node).__name__}")
        return method(node)

    def _generate_Program(self, node: Program) -> str:
        if not node.statements:
            return ""
        return "\n".join(self.generate(statement) for statement in node.statements) + "\n"

    def _generate_VarDec(self, node: VarDec) -> str:
        if node.initializer is None:
            return f"{node.name} = None"
        return f"{node.name} = {self.generate(node.initializer)}"

    def _generate_Literal(self, node: Literal) -> str:
        return repr(node.value)

    def _generate_Identifier(self, node: Identifier) -> str:
        return node.name

    def _generate_BinaryOp(self, node: BinaryOp) -> str:
        operators = {
            "&&": "and",
            "||": "or",
        }
        operator = operators.get(node.operator, node.operator)
        left = self._generate_binary_operand(node.left)
        right = self._generate_binary_operand(node.right)
        return f"{left} {operator} {right}"

    def _generate_binary_operand(self, node) -> str:
        generated_code = self.generate(node)
        if isinstance(node, BinaryOp):
            return f"({generated_code})"
        return generated_code

    def _generate_UnaryOp(self, node: UnaryOp) -> str:
        operators = {
            "!": "not ",
            "-": "-",
            "+": "+",
        }
        operator = operators.get(node.operator)
        if operator is None:
            raise ValueError(f"Unsupported unary operator: {node.operator}")

        operand = self.generate(node.operand)
        if isinstance(node.operand, BinaryOp):
            operand = f"({operand})"
        return f"{operator}{operand}"
