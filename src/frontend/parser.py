from .tokens import TokenType
from .errors import ParserError

from ..ast_nodes import (
    Literal, Identifier, BinaryOp, UnaryOp, FunctionCall,
    MemberAccess, ObjectCreation, This, Program, Block,
    VarDec, Assignment, ExprSt, UpdSt, IfSt, WhileSt,
    ForSt, BreakSt, ContinueSt, Comment, Parameter,
    FunctDec, ReturnSt, PrintSt, InputSt, Endl,
    ConstructorInit, ConstructorDec, ClassDec
)


DATA_TYPES = {"int", "float", "double", "bool", "string"}
ASSIGNMENT_OPERATORS = {"=", "+=", "-=", "*=", "/=", "%="}
ACCESS_MODIFIERS = {"public", "private", "protected"}


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0
        self.class_names = set()
    #navigation
    def current(self):
        return self.tokens[self.position]

    def advance(self):
        token = self.current()
        if token.type != TokenType.EOF:
            self.position += 1
        return token

    def peek(self, offset=1):
        index = min(self.position + offset, len(self.tokens) - 1)
        return self.tokens[index]

    def check_at(self, offset, *values):
        token = self.peek(offset)
        return (
            token.type in (
                TokenType.KEYWORD,
                TokenType.OPERATOR,
                TokenType.SEPARATOR
            )
            and token.value in values
        )

    def check(self, *values):
        return self.check_at(0, *values)

    def match(self, *values):
        if self.check(*values):
            self.advance()
            return True
        return False

    def expect(self, value):
        if self.check(value):
            return self.advance()
        self.error(f"Expected '{value}'")

    def expect_type(self, token_type):
        if self.current().type == token_type:
            return self.advance()
        self.error(f"Expected {token_type.name}")

    def error(self, message):
        token = self.current()
        raise ParserError(message, token.line, token.column)
    #namespace and datatypes
    def check_std_name(self, name):
        return self.check(name) or (
            self.check("std")
            and self.check_at(1, "::")
            and self.check_at(2, name)
        )

    def expect_std_name(self, name):
        if self.match("std"):
            self.expect("::")
        return self.expect(name)

    def is_class_type(self):
        token = self.current()
        return (
            token.type == TokenType.IDENTIFIER
            and token.value in self.class_names
        )

    def is_data_type(self):
        return (
            self.check(*DATA_TYPES)
            or self.check_std_name("string")
            or self.is_class_type()
        )

    def parse_type(self, allow_void=False):
        if self.check_std_name("string"):
            self.expect_std_name("string")
            return "string"
        if self.check(*DATA_TYPES) or self.is_class_type():
            return self.advance().value
        if allow_void and self.check("void"):
            return self.advance().value
        self.error("Expected data type")
    #espresions
    def parse_expression(self):
        return self.parse_logical_or()

    def parse_binary(self, parse_operand, operators):
        left = parse_operand()
        while self.check(*operators):
            operator = self.advance().value
            right = parse_operand()
            left = BinaryOp(left, operator, right)
        return left

    def parse_logical_or(self):
        return self.parse_binary(self.parse_logical_and, ("||",))

    def parse_logical_and(self):
        return self.parse_binary(self.parse_equality, ("&&",))

    def parse_equality(self):
        return self.parse_binary(self.parse_comparison, ("==", "!="))

    def parse_comparison(self):
        return self.parse_binary(self.parse_additive, ("<", ">", "<=", ">="))

    def parse_additive(self):
        return self.parse_binary(self.parse_multiplicative, ("+", "-"))

    def parse_multiplicative(self):
        return self.parse_binary(self.parse_unary, ("*", "/", "%"))

    def parse_unary(self):
        if self.check("!", "-", "+"):
            operator = self.advance().value
            operand = self.parse_unary()
            return UnaryOp(operator, operand)
        return self.parse_postfix()

    def parse_postfix(self):
        expression = self.parse_primary()
        while True:
            if self.match("("):
                arguments = self.parse_arguments()
                expression = FunctionCall(expression, arguments)
            elif self.match("."):
                member = self.expect_type(TokenType.IDENTIFIER)
                expression = MemberAccess(expression, member.value)
            elif self.match("->"):
                if not isinstance(expression, This):
                    self.error("General pointers are not supported")
                member = self.expect_type(TokenType.IDENTIFIER)
                expression = MemberAccess(expression, member.value)
            else:
                break
        return expression

    def parse_arguments(self):
        arguments = []
        if not self.check(")"):
            arguments.append(self.parse_expression())
            while self.match(","):
                arguments.append(self.parse_expression())
        self.expect(")")
        return arguments

    def parse_primary(self):
        token = self.current()
        if token.type == TokenType.INTEGER:
            self.advance()
            return Literal(int(token.value))
        if token.type == TokenType.FLOAT:
            self.advance()
            return Literal(float(token.value))
        if token.type == TokenType.STRING:
            self.advance()
            return Literal(self.decode_string(token))
        if token.type == TokenType.BOOLEAN:
            self.advance()
            return Literal(token.value == "true")
        #object creation
        if self.is_class_type() and self.check_at(1, "("):
            type_name = self.advance().value
            self.expect("(")
            return ObjectCreation(type_name, self.parse_arguments())

        if token.type == TokenType.IDENTIFIER:
            self.advance()
            return Identifier(token.value)
        if self.match("this"):
            return This()
        if self.match("("):
            expression = self.parse_expression()
            self.expect(")")
            return expression
        self.error("Expected expression")

    def decode_string(self, token):
        text = token.value[1:-1]
        result = ""
        i = 0
        escapes = {
            "n": "\n", "t": "\t", "r": "\r",
            '"': '"', "\\": "\\"
        }
        while i < len(text):
            if text[i] == "\\":
                i += 1
                if i >= len(text) or text[i] not in escapes:
                    raise ParserError(
                        "Unsupported string escape sequence",
                        token.line, token.column
                    )
                result += escapes[text[i]]
            else:
                result += text[i]
            i += 1
        return result
    #program+ stements
    def parse(self):
        statements = []
        while self.current().type != TokenType.EOF:
            if self.match("using"):
                self.expect("namespace")
                self.expect("std")
                self.expect(";")
                continue
            if self.check("class"):
                statements.append(self.parse_class())
            elif self.is_function_declaration():
                statements.append(self.parse_function_declaration())
            else:
                statements.append(self.parse_statement())
        return Program(statements)

    def parse_statement(self):
        if self.current().type == TokenType.COMMENT:
            token = self.advance()
            return Comment(token.value[2:].strip())
        if self.check("{"):
            return self.parse_block()
        if self.check("if"):
            return self.parse_if()
        if self.check("while"):
            return self.parse_while()
        if self.check("for"):
            return self.parse_for()
        if self.match("break"):
            self.expect(";")
            return BreakSt()
        if self.match("continue"):
            self.expect(";")
            return ContinueSt()

        if self.check("return"):
            statement = self.parse_return()
        elif self.check_std_name("cout"):
            statement = self.parse_print()
        elif self.check_std_name("cin"):
            statement = self.parse_input()
        elif self.is_variable_declaration():
            statement = self.parse_variable_declaration()
        else:
            statement = self.parse_simple_statement()
        self.expect(";")
        return statement

    def parse_block(self):
        self.expect("{")
        statements = []
        while not self.check("}"):
            if self.current().type == TokenType.EOF:
                self.error("Expected '}'")
            statements.append(self.parse_statement())
        self.expect("}")
        return Block(statements)

    def parse_body(self):
        comments = []
        while self.current().type == TokenType.COMMENT:
            token = self.advance()
            comments.append(Comment(token.value[2:].strip()))
        if self.check("{"):
            block = self.parse_block()
            return Block(comments + block.statements)
        return Block(comments + [self.parse_statement()])
    #var dec+assignement
    def is_variable_declaration(self):
        if self.is_class_type():
            return self.peek().type == TokenType.IDENTIFIER
        return self.is_data_type()

    def parse_variable_declaration(self, is_field=False):
        type_name = self.parse_type()
        name = self.expect_type(TokenType.IDENTIFIER).value
        initializer = None
        if self.match("="):
            initializer = self.parse_expression()
        elif type_name in self.class_names:
            #dir init
            if not is_field and self.match("("):
                if self.check(")"):
                    self.error("Use a declaration without () for default object construction")
                arguments = self.parse_arguments()
            else:
                arguments = []
            initializer = ObjectCreation(type_name, arguments)
        return VarDec(type_name, name, initializer)

    def validate_target(self, target):
        if not isinstance(target, (Identifier, MemberAccess)):
            self.error("Invalid assignment or update target")

    def parse_simple_statement(self):
        if self.check("++", "--"):
            operator = self.advance().value
            target = self.parse_postfix()
            self.validate_target(target)
            return UpdSt(target, operator)
        expression = self.parse_expression()
        if self.check(*ASSIGNMENT_OPERATORS):
            self.validate_target(expression)
            operator = self.advance().value
            value = self.parse_expression()
            return Assignment(expression, operator, value)
        if self.check("++", "--"):
            self.validate_target(expression)
            operator = self.advance().value
            return UpdSt(expression, operator)
        return ExprSt(expression)
    #control flow
    def parse_if(self):
        self.expect("if")
        self.expect("(")
        condition = self.parse_expression()
        self.expect(")")
        then_branch = self.parse_body()
        else_branch = None
        if self.match("else"):
            if self.check("if"):
                else_branch = self.parse_if()
            else:
                else_branch = self.parse_body()
        return IfSt(condition, then_branch, else_branch)

    def parse_while(self):
        self.expect("while")
        self.expect("(")
        condition = self.parse_expression()
        self.expect(")")
        body = self.parse_body()
        return WhileSt(condition, body)

    def parse_for(self):
        self.expect("for")
        self.expect("(")
        initializer = None
        if not self.check(";"):
            if self.is_variable_declaration():
                initializer = self.parse_variable_declaration()
            else:
                initializer = self.parse_simple_statement()
        self.expect(";")
        condition = None
        if not self.check(";"):
            condition = self.parse_expression()
        self.expect(";")
        update = None
        if not self.check(")"):
            update = self.parse_simple_statement()
        self.expect(")")
        body = self.parse_body()
        return ForSt(initializer, condition, update, body)
    #funct
    def is_function_declaration(self):
        if not (self.is_data_type() or self.check("void")):
            return False
        offset = 3 if self.check("std") else 1
        if not (
            self.peek(offset).type == TokenType.IDENTIFIER
            and self.check_at(offset + 1, "(")
        ):
            return False
        #funct declarations
        if not self.is_class_type():
            return True
        if self.check_at(offset + 2, ")"):
            return True
        depth = 0
        index = offset + 1
        while self.peek(index).type != TokenType.EOF:
            if self.check_at(index, "("):
                depth += 1
            elif self.check_at(index, ")"):
                depth -= 1
                if depth == 0:
                    return self.check_at(index + 1, "{")
            index += 1
        return False

    def parse_function_declaration(self):
        return_type = self.parse_type(allow_void=True)
        name = self.expect_type(TokenType.IDENTIFIER).value
        self.expect("(")
        parameters = self.parse_parameters()
        body = self.parse_block()
        return FunctDec(return_type, name, parameters, body)

    def parse_parameters(self):
        parameters = []
        if not self.check(")"):
            while True:
                type_name = self.parse_type()
                name = self.expect_type(TokenType.IDENTIFIER).value
                parameters.append(Parameter(type_name, name))
                if not self.match(","):
                    break
        self.expect(")")
        return parameters

    def parse_return(self):
        self.expect("return")
        value = None
        if not self.check(";"):
            value = self.parse_expression()
        return ReturnSt(value)
    #cin cout
    def parse_print(self):
        self.expect_std_name("cout")
        self.expect("<<")
        values = []
        while True:
            if self.check_std_name("endl"):
                self.expect_std_name("endl")
                values.append(Endl())
            else:
                values.append(self.parse_additive())
            if not self.match("<<"):
                break
        return PrintSt(values)

    def parse_input(self):
        self.expect_std_name("cin")
        self.expect(">>")
        targets = []
        while True:
            target = self.parse_postfix()
            self.validate_target(target)
            targets.append(target)
            if not self.match(">>"):
                break
        return InputSt(targets)
    #oop
    def parse_class(self):
        self.expect("class")
        name = self.expect_type(TokenType.IDENTIFIER).value
        self.class_names.add(name)
        base_class = None
        if self.match(":"):
            self.match(*ACCESS_MODIFIERS)
            base_class = self.expect_type(TokenType.IDENTIFIER).value
        self.expect("{")
        members = []
        while not self.check("}"):
            if self.current().type == TokenType.EOF:
                self.error("Expected '}' in class declaration")
            if self.current().type == TokenType.COMMENT:
                token = self.advance()
                members.append(Comment(token.value[2:].strip()))
            elif self.match(*ACCESS_MODIFIERS):
                self.expect(":")
            elif (
                self.current().type == TokenType.IDENTIFIER
                and self.current().value == name
                and self.check_at(1, "(")
            ):
                members.append(self.parse_constructor())
            elif self.is_function_declaration():
                members.append(self.parse_function_declaration())
            elif self.is_data_type():
                members.append(self.parse_variable_declaration(is_field=True))
                self.expect(";")
            else:
                self.error("Expected class member")

        self.expect("}")
        self.expect(";")
        return ClassDec(name, base_class, members)

    def parse_constructor(self):
        name = self.expect_type(TokenType.IDENTIFIER).value
        self.expect("(")
        parameters = self.parse_parameters()
        initializers = []
        if self.match(":"):
            while True:
                initializer_name = self.expect_type(TokenType.IDENTIFIER).value
                self.expect("(")
                arguments = self.parse_arguments()
                initializers.append(ConstructorInit(initializer_name, arguments))
                if not self.match(","):
                    break
        body = self.parse_block()
        return ConstructorDec(name, parameters, body, initializers)
