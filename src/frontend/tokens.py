from enum import Enum, auto
from dataclasses import dataclass


class TokenType(Enum):
    KEYWORD=auto()
    IDENTIFIER=auto()
    #literals
    INTEGER=auto()
    FLOAT=auto()
    STRING=auto()
    BOOLEAN=auto()
    #symbols
    OPERATOR=auto()
    SEPARATOR=auto()
    #other tokens
    COMMENT=auto()
    EOF=auto()

@dataclass
class Token:
    type: TokenType
    value: str
    line: int
    column: int


KEYWORDS={
    "int","float","double","bool","string","void",
    "if","else","for","while","return","break","continue",
    "class","public","private","protected","this",
    "cout","cin","endl",
    "using","namespace","std"
}


OPERATORS={
    "+","-","*","/","%",
    "=","+=","-=","*=","/=","%=",
    "==","!=","<",">","<=",">=",
    "&&","||","!",
    "++","--",
    "<<",">>",
    ".","->","::"
}

SEPARATORS={"(",")","{","}",";",",",":"}

BOOLEAN_LITERALS={"true","false"}
