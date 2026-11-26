#!!PT VLAD!!
#!!! CITESTE
#AST structure	Expected Python interpretation
#ClassDec	Class definition
#ClassDec.base_class	Parent class
#VarDec inside a class	Instance field
#FunctDec inside a class	Method with self
#ConstructorDec	__init__()
#ConstructorInit for a parent	super().__init__(...)
#ConstructorInit for a field	Field initialization
#This()	self
#ObjectCreation	Class instantiation
#MemberAccess	Object attribute access
#structura interfetei, sterge comentariile astea dupa ce nuti mai trebuie
from __future__ import annotations
from dataclasses import dataclass, field

class ASTNode:
    pass

class Expression(ASTNode):
    pass

class Statement(ASTNode):
    pass

@dataclass
class Program(ASTNode):
    statements: list[Statement]

@dataclass
class Block(Statement):
    statements: list[Statement]

@dataclass
class Literal(Expression):
    value: int | float | str | bool

@dataclass
class Identifier(Expression):
    name: str

@dataclass
class BinaryOp(Expression):
    left: Expression
    operator: str
    right: Expression

@dataclass
class UnaryOp(Expression):
    operator: str
    operand: Expression

@dataclass
class FunctionCall(Expression):
    function: Expression
    arguments: list[Expression]

@dataclass
class MemberAccess(Expression):
    object: Expression
    member: str

@dataclass
class ObjectCreation(Expression):
    type_name: str
    arguments: list[Expression]

@dataclass
class This(Expression):
    pass

@dataclass
class VarDec(Statement):
    type_name: str
    name: str
    initializer: Expression | None = None

@dataclass
class Assignment(Statement):
    target: Expression
    operator: str
    value: Expression

@dataclass
class ExprSt(Statement):
    expression: Expression

@dataclass
class UpdSt(Statement):
    target: Expression
    operator: str

@dataclass
class IfSt(Statement):
    condition: Expression
    then_branch: Block
    else_branch: Block | IfSt | None = None

@dataclass
class WhileSt(Statement):
    condition: Expression
    body: Block

@dataclass
class ForSt(Statement):
    initializer: Statement | None
    condition: Expression | None
    update: Statement | None
    body: Block

@dataclass
class BreakSt(Statement):
    pass

@dataclass
class ContinueSt(Statement):
    pass

#funct
@dataclass
class Parameter(ASTNode):
    type_name: str
    name: str

@dataclass
class FunctDec(Statement):
    return_type: str
    name: str
    parameters: list[Parameter]
    body: Block

@dataclass
class ReturnSt(Statement):
    value: Expression | None = None

#oop
@dataclass
class ConstructorInit(ASTNode):
    name: str
    arguments: list[Expression]

@dataclass
class ConstructorDec(Statement):
    name: str
    parameters: list[Parameter]
    body: Block
    initializers: list[ConstructorInit] = field(
        default_factory=list
    )

@dataclass
class ClassDec(Statement):
    name: str
    base_class: str | None
    members: list[Statement]

#input output
@dataclass
class Endl(Expression):
    pass

@dataclass
class PrintSt(Statement):
    values: list[Expression]

@dataclass
class InputSt(Statement):
    targets: list[Expression]

@dataclass
class Comment(Statement):
    text: str
