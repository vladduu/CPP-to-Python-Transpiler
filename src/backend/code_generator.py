"""Generate Python code from the transpiler's AST."""

from src.ast_nodes import BinaryOp, Identifier, Literal, Program, VarDec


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
        left = self.generate(node.left)
        right = self.generate(node.right)
        return f"{left} {operator} {right}"
