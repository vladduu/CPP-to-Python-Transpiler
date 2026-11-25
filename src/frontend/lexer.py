import re
from .tokens import (Token,TokenType,KEYWORDS,OPERATORS,SEPARATORS,BOOLEAN_LITERALS)
from .errors import LexerError

IDENTIFIER_PATTERN=re.compile(r"[a-zA-Z_][a-zA-Z0-9_]*")
NUMBER_PATTERN=re.compile(r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")
INCLUDE_PATTERN=re.compile(r'#[ \t]*include[ \t]*(?:<[^>\n]+>|"[^"\n]+")[ \t]*(?=\n|//|$)')
SORTED_OPERATORS=sorted(OPERATORS,key=len,reverse=True)

class Lexer:
    def __init__(self,source):
        self.source=source.replace("\r\n","\n").replace("\r","\n")
        self.position=0
        self.line=1
        self.column=1
    def advance(self,count=1):
        for _ in range(count):
            if self.source[self.position]=="\n":
                self.line+=1
                self.column=1
            else:
                self.column+=1
            self.position+=1
    def rdstring(self):
        start=self.position
        line=self.line
        column=self.column
        self.advance()
        while self.position<len(self.source):
            character=self.source[self.position]
            if character=="\n":
                break
            if character=='"':
                self.advance()
                value=self.source[start:self.position]
                return Token(TokenType.STRING,value,line,column)
            if character=="\\":
                self.advance()
                if self.position>=len(self.source):
                    break
                if self.source[self.position]=="\n":
                    break
            self.advance()
        raise LexerError("Unterminated string literal",line,column)
    def rdcomment(self):
        start=self.position
        line=self.line
        column=self.column
        while self.position<len(self.source):
            if self.source[self.position]=="\n":
                break
            self.advance()
        value=self.source[start:self.position]
        return Token(TokenType.COMMENT,value,line,column)
    def tokenize(self):
        tokens=[]
        while self.position<len(self.source):
            character=self.source[self.position]
            line=self.line
            column=self.column
            #whitespace
            if character.isspace():
                self.advance()
                continue
            #directvies
            if character=="#":
                listart=self.position-self.column+1
                prefix=self.source[listart:self.position]
                match=INCLUDE_PATTERN.match(self.source,self.position)
                if match and not prefix.strip():
                    self.advance(len(match.group()))
                    continue
                raise LexerError("Unsupported preprocessor directive",line,column)
            #comment
            if self.source.startswith("//",self.position):
                tokens.append(self.rdcomment())
                continue
            #string lit
            if character=='"':
                tokens.append(self.rdstring())
                continue
            #keywords,identifiers,booleans
            match=IDENTIFIER_PATTERN.match(self.source,self.position)
            if match:
                value=match.group()
                if value in BOOLEAN_LITERALS:
                    toktype=TokenType.BOOLEAN
                elif value in KEYWORDS:
                    toktype=TokenType.KEYWORD
                else:
                    toktype=TokenType.IDENTIFIER
                tokens.append(Token(toktype,value,line,column))
                self.advance(len(value))
                continue
            #int,floatingpoint lit
            match=NUMBER_PATTERN.match(self.source,self.position)
            if match:
                value=match.group()
                if "." in value or "e" in value.lower():
                    toktype=TokenType.FLOAT
                else:
                    toktype=TokenType.INTEGER
                tokens.append(Token(toktype,value,line,column))
                self.advance(len(value))
                continue
            #op
            opfound=False
            for operator in SORTED_OPERATORS:
                if self.source.startswith(operator,self.position):
                    tokens.append(Token(TokenType.OPERATOR,operator,line,column))
                    self.advance(len(operator))
                    opfound=True
                    break
            if opfound:
                continue
            #separators
            if character in SEPARATORS:
                tokens.append(Token(TokenType.SEPARATOR,character,line,column))
                self.advance()
                continue
            #invalid char
            raise LexerError(f"Unexpected character '{character}'",line,column)
        #end
        tokens.append(Token(TokenType.EOF,"",self.line,self.column))
        return tokens
