"""Generate Python code from the transpiler's AST."""

from src.ast_nodes import (
    Assignment,
    BinaryOp,
    Block,
    BreakSt,
    ClassDec,
    Comment,
    ContinueSt,
    ConstructorDec,
    Endl,
    ExprSt,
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


class CodeGenerator:
    def __init__(self):
        self.indent_level = 0
        self.loop_updates = []
        self.class_fields = []
        self.class_members = []
        self.class_bases = []
        self.function_locals = []
        self.variable_types = [{}]

    def generate(self, node):
        method_name = f"_generate_{type(node).__name__}"
        method = getattr(self, method_name, None)
        if method is None:
            raise TypeError(f"Unsupported AST node: {type(node).__name__}")
        return method(node)

    def _line(self, code: str) -> str:
        return f"{'    ' * self.indent_level}{code}\n"

    def _generate_Program(self, node: Program) -> str:
        code = "".join(self.generate(statement) for statement in node.statements)
        has_main = any(
            isinstance(statement, FunctDec) and statement.name == "main"
            for statement in node.statements
        )
        if has_main:
            if code and not code.endswith("\n\n"):
                code += "\n"
            code += 'if __name__ == "__main__":\n    main()\n'
        return code

    def _generate_Block(self, node: Block) -> str:
        self.indent_level += 1
        try:
            if not node.statements:
                return self._line("pass")
            return "".join(self.generate(statement) for statement in node.statements)
        finally:
            self.indent_level -= 1

    def _generate_VarDec(self, node: VarDec) -> str:
        self.variable_types[-1][node.name] = node.type_name
        if node.initializer is None:
            code = self._line(f"{node.name} = None")
        else:
            code = self._line(f"{node.name} = {self.generate(node.initializer)}")
        if self.function_locals:
            self.function_locals[-1].add(node.name)
        return code

    def _generate_Assignment(self, node: Assignment) -> str:
        target = self.generate(node.target)
        value = self.generate(node.value)
        return self._line(f"{target} {node.operator} {value}")

    def _generate_ExprSt(self, node: ExprSt) -> str:
        return self._line(self.generate(node.expression))

    def _generate_UpdSt(self, node: UpdSt) -> str:
        operators = {
            "++": "+= 1",
            "--": "-= 1",
        }
        operation = operators.get(node.operator)
        if operation is None:
            raise ValueError(f"Unsupported update operator: {node.operator}")
        return self._line(f"{self.generate(node.target)} {operation}")

    def _generate_IfSt(self, node: IfSt) -> str:
        return self._generate_if_branch(node, "if")

    def _generate_if_branch(self, node: IfSt, keyword: str) -> str:
        code = self._line(f"{keyword} {self.generate(node.condition)}:")
        code += self.generate(node.then_branch)
        if isinstance(node.else_branch, IfSt):
            code += self._generate_if_branch(node.else_branch, "elif")
        elif isinstance(node.else_branch, Block):
            code += self._line("else:")
            code += self.generate(node.else_branch)
        return code

    def _generate_WhileSt(self, node: WhileSt) -> str:
        code = self._line(f"while {self.generate(node.condition)}:")
        self.loop_updates.append(None)
        try:
            return code + self.generate(node.body)
        finally:
            self.loop_updates.pop()

    def _generate_ForSt(self, node: ForSt) -> str:
        code = ""
        if node.initializer is not None:
            code += self.generate(node.initializer)

        condition = "True" if node.condition is None else self.generate(node.condition)
        code += self._line(f"while {condition}:")

        self.indent_level += 1
        self.loop_updates.append(node.update)
        try:
            body_code = "".join(
                self.generate(statement) for statement in node.body.statements
            )
            update_code = ""
            if node.update is not None and self._block_falls_through(node.body):
                update_code = self.generate(node.update)
            if not body_code and not update_code:
                code += self._line("pass")
            else:
                code += body_code + update_code
        finally:
            self.loop_updates.pop()
            self.indent_level -= 1
        return code

    def _block_falls_through(self, node: Block) -> bool:
        if not node.statements:
            return True
        return not isinstance(
            node.statements[-1],
            (BreakSt, ContinueSt, ReturnSt),
        )

    def _generate_BreakSt(self, node: BreakSt) -> str:
        return self._line("break")

    def _generate_ContinueSt(self, node: ContinueSt) -> str:
        code = ""
        if self.loop_updates and self.loop_updates[-1] is not None:
            code += self.generate(self.loop_updates[-1])
        return code + self._line("continue")

    def _generate_ReturnSt(self, node: ReturnSt) -> str:
        if node.value is None:
            return self._line("return")
        return self._line(f"return {self.generate(node.value)}")

    def _generate_PrintSt(self, node: PrintSt) -> str:
        values = list(node.values)
        ends_with_newline = bool(values) and isinstance(values[-1], Endl)
        if ends_with_newline:
            values.pop()

        arguments = ", ".join(self.generate(value) for value in values)
        options = "sep=''" if ends_with_newline else "sep='', end=''"
        separator = ", " if arguments else ""
        return self._line(f"print({arguments}{separator}{options})")

    def _generate_InputSt(self, node: InputSt) -> str:
        return "".join(
            self._line(
                f"{self.generate(target)} = "
                f"{self._input_expression(self._target_type(target))}"
            )
            for target in node.targets
        )

    def _generate_Endl(self, node: Endl) -> str:
        return repr("\n")

    def _generate_Comment(self, node: Comment) -> str:
        prefix = "# " if node.text else "#"
        return self._line(f"{prefix}{node.text}")

    def _target_type(self, target) -> str | None:
        if isinstance(target, Identifier):
            for scope in reversed(self.variable_types):
                if target.name in scope:
                    return scope[target.name]
            if self.class_fields:
                for field in self.class_fields[-1]:
                    if field.name == target.name:
                        return field.type_name
        if (
            isinstance(target, MemberAccess)
            and isinstance(target.object, This)
            and self.class_fields
        ):
            for field in self.class_fields[-1]:
                if field.name == target.member:
                    return field.type_name
        return None

    def _input_expression(self, type_name: str | None) -> str:
        conversions = {
            "int": "int(input())",
            "float": "float(input())",
            "double": "float(input())",
            "bool": "input().strip().lower() == 'true'",
            "string": "input()",
        }
        return conversions.get(type_name, "input()")

    def _generate_FunctDec(self, node: FunctDec) -> str:
        parameter_names = [self.generate(parameter) for parameter in node.parameters]
        is_method = bool(self.class_members)
        if is_method:
            parameter_names.insert(0, "self")
        parameters = ", ".join(parameter_names)
        code = self._line(f"def {node.name}({parameters}):")
        self.function_locals.append({parameter.name for parameter in node.parameters})
        self.variable_types.append({
            parameter.name: parameter.type_name for parameter in node.parameters
        })
        try:
            code += self.generate(node.body)
        finally:
            self.variable_types.pop()
            self.function_locals.pop()
        code += "\n"
        return code

    def _generate_Parameter(self, node: Parameter) -> str:
        return node.name

    def _generate_Literal(self, node: Literal) -> str:
        return repr(node.value)

    def _generate_Identifier(self, node: Identifier) -> str:
        if (
            self.class_members
            and self.function_locals
            and node.name in self.class_members[-1]
            and node.name not in self.function_locals[-1]
        ):
            return f"self.{node.name}"
        return node.name

    def _generate_This(self, node: This) -> str:
        return "self"

    def _generate_MemberAccess(self, node: MemberAccess) -> str:
        return f"{self.generate(node.object)}.{node.member}"

    def _generate_ObjectCreation(self, node: ObjectCreation) -> str:
        arguments = ", ".join(
            self.generate(argument) for argument in node.arguments
        )
        return f"{node.type_name}({arguments})"

    def _generate_FunctionCall(self, node: FunctionCall) -> str:
        function = self.generate(node.function)
        arguments = ", ".join(
            self.generate(argument) for argument in node.arguments
        )
        return f"{function}({arguments})"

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

    def _generate_ClassDec(self, node: ClassDec) -> str:
        fields = [member for member in node.members if isinstance(member, VarDec)]
        constructors = [
            member for member in node.members if isinstance(member, ConstructorDec)
        ]
        methods = [member for member in node.members if isinstance(member, FunctDec)]
        if len(constructors) > 1:
            raise ValueError("Constructor overloading is not supported")

        members = {field.name for field in fields}
        members.update(method.name for method in methods)
        header = f"class {node.name}"
        if node.base_class is not None:
            header += f"({node.base_class})"
        code = self._line(f"{header}:")

        self.indent_level += 1
        self.class_fields.append(fields)
        self.class_members.append(members)
        self.class_bases.append(node.base_class)
        try:
            if constructors:
                code += self.generate(constructors[0])
            elif fields:
                code += self._generate_default_constructor(fields)

            code += "".join(self.generate(method) for method in methods)
            if not constructors and not fields and not methods:
                code += self._line("pass")
        finally:
            self.class_bases.pop()
            self.class_members.pop()
            self.class_fields.pop()
            self.indent_level -= 1

        if not code.endswith("\n\n"):
            code += "\n"
        return code

    def _generate_default_constructor(self, fields: list[VarDec]) -> str:
        code = self._line("def __init__(self):")
        self.indent_level += 1
        self.function_locals.append(set())
        try:
            for field in fields:
                value = "None"
                if field.initializer is not None:
                    value = self.generate(field.initializer)
                code += self._line(f"self.{field.name} = {value}")
        finally:
            self.function_locals.pop()
            self.indent_level -= 1
        return code + "\n"

    def _generate_ConstructorDec(self, node: ConstructorDec) -> str:
        parameters = ", ".join(parameter.name for parameter in node.parameters)
        signature = "self" if not parameters else f"self, {parameters}"
        code = self._line(f"def __init__({signature}):")

        initializers = {initializer.name: initializer for initializer in node.initializers}
        base_class = self.class_bases[-1]
        self.indent_level += 1
        self.function_locals.append({parameter.name for parameter in node.parameters})
        self.variable_types.append({
            parameter.name: parameter.type_name for parameter in node.parameters
        })
        try:
            if base_class is not None:
                base_initializer = initializers.get(base_class)
                arguments = [] if base_initializer is None else base_initializer.arguments
                generated_arguments = ", ".join(
                    self.generate(argument) for argument in arguments
                )
                code += self._line(f"super().__init__({generated_arguments})")

            for field in self.class_fields[-1]:
                initializer = initializers.get(field.name)
                if initializer is not None:
                    if len(initializer.arguments) != 1:
                        raise ValueError(
                            f"Field initializer for '{field.name}' must have one value"
                        )
                    value = self.generate(initializer.arguments[0])
                elif field.initializer is not None:
                    value = self.generate(field.initializer)
                else:
                    value = "None"
                code += self._line(f"self.{field.name} = {value}")

            code += "".join(
                self.generate(statement) for statement in node.body.statements
            )
            if (
                base_class is None
                and not self.class_fields[-1]
                and not node.body.statements
            ):
                code += self._line("pass")
        finally:
            self.variable_types.pop()
            self.function_locals.pop()
            self.indent_level -= 1
        return code + "\n"
