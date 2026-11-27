import unittest

from src.frontend.lexer import Lexer
from src.frontend.tokens import TokenType, Token
from src.frontend.errors import LexerError

class TestLexer(unittest.TestCase):
    def testvardec(self):
        tokens=Lexer("int x = 5;").tokenize()
        expected=[
            Token(TokenType.KEYWORD,"int",1,1),
            Token(TokenType.IDENTIFIER,"x",1,5),
            Token(TokenType.OPERATOR,"=",1,7),
            Token(TokenType.INTEGER,"5",1,9),
            Token(TokenType.SEPARATOR,";",1,10),
            Token(TokenType.EOF,"",1,11)
        ]
        self.assertEqual(tokens,expected)
    def testlit(self):
        tokens=Lexer('10 3.14 "Hello" true false').tokenize()
        expected=[
            TokenType.INTEGER,
            TokenType.FLOAT,
            TokenType.STRING,
            TokenType.BOOLEAN,
            TokenType.BOOLEAN,
            TokenType.EOF
        ]
        self.assertEqual([token.type for token in tokens],expected)
    def testop(self):
        source="+ - * / % == != <= >= && || ! ++ -- << >> ="
        tokens=Lexer(source).tokenize()
        self.assertEqual([token.value for token in tokens[:-1]],source.split())
        for token in tokens[:-1]:
            self.assertEqual(token.type,TokenType.OPERATOR)
    def testide(self):
        tokens=Lexer("number player1 _value integer").tokenize()
        for token in tokens[:-1]:
            self.assertEqual(token.type, TokenType.IDENTIFIER)
    def testcomm(self):
        tokens=Lexer("// Hello world\nint x;").tokenize()
        self.assertEqual(tokens[0].type,TokenType.COMMENT)
        self.assertEqual(tokens[0].value,"// Hello world")
        self.assertEqual(tokens[1].line,2)
        self.assertEqual(tokens[1].column,1)
    def testline_col(self):
        tokens=Lexer("int x;\n  int y;").tokenize()
        self.assertEqual(tokens[0].line,1)
        self.assertEqual(tokens[0].column,1)
        self.assertEqual(tokens[3].line,2)
        self.assertEqual(tokens[3].column,3)
    def testinclude(self):
        source="#include <iostream>\nint x;"
        tokens=Lexer(source).tokenize()
        self.assertEqual(tokens[0].value,"int")
        self.assertEqual(tokens[0].line,2)
        self.assertEqual(tokens[0].column,1)
    def testescstr(self):
        source=r'"Hello \"world\""'
        tokens=Lexer(source).tokenize()
        self.assertEqual(tokens[0].type,TokenType.STRING)
        self.assertEqual(tokens[0].value,source)
        self.assertEqual(len(tokens),2)
    def testinvchar(self):
        with self.assertRaises(LexerError) as context:
            Lexer("int x = 5 @ 2;").tokenize()
        self.assertEqual(context.exception.line,1)
        self.assertEqual(context.exception.column,11)
        self.assertEqual(context.exception.message,"Unexpected character '@'")
    def testuntermstr(self):
        with self.assertRaises(LexerError) as context:
            Lexer('string name = "Hello;').tokenize()
        self.assertEqual(context.exception.line,1)
        self.assertEqual(context.exception.column,15)
        self.assertEqual(context.exception.message,"Unterminated string literal")
    def testemptysource(self):
        tokens=Lexer("").tokenize()
        self.assertEqual(tokens,[Token(TokenType.EOF,"",1,1)])
if __name__ == "__main__":
    unittest.main()
