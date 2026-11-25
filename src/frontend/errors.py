class TranspilerError(Exception):
    def __init__(self,message,line,column):
        self.message=message
        self.line=line
        self.column=column
        super().__init__(f"{self.errtype} at line {line},column {column}:{message}")
    errtype="Transpiler error"
class LexerError(TranspilerError):
    errtype="Lexical error"
class ParserError(TranspilerError):
    errtype="Syntax error"
    

