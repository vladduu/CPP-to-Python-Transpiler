import unittest

from src.frontend.lexer import Lexer
from src.frontend.parser import Parser
from src.frontend.tokens import TokenType
from src.frontend.errors import ParserError
from src.ast_nodes import (Program,Block,Literal,Identifier,BinaryOp,UnaryOp,FunctionCall,MemberAccess,ObjectCreation,This,VarDec,Assignment,ExprSt,UpdSt,IfSt,WhileSt,ForSt,BreakSt,ContinueSt,Parameter,FunctDec,ReturnSt,ConstructorInit,ConstructorDec,ClassDec,PrintSt,InputSt,Endl,Comment)

class TestParser(unittest.TestCase):
    def parse(self,source):
        return Parser(Lexer(source).tokenize()).parse()

    def expression(self,source):
        parser=Parser(Lexer(source).tokenize())
        result=parser.parse_expression()
        parser.expect_type(TokenType.EOF)
        return result
    #expressions
    def testlit(self):
        for source, value in [('42', 42),('3.14', 3.14),('"Hello"', 'Hello'),('true', True),('false', False)]:
            with self.subTest(source=source):
                result=self.expression(source)
                self.assertEqual(result,Literal(value))
                self.assertIs(type(result.value),type(value))

    def testarithprec(self):
        self.assertEqual(self.expression('2 + 3 * 4'),BinaryOp(Literal(2),'+',BinaryOp(Literal(3),'*',Literal(4))))
    
    def testparentheses(self):
        self.assertEqual(self.expression('(2 + 3) * 4'),BinaryOp(BinaryOp(Literal(2),'+',Literal(3)),'*',Literal(4)))
    
    def testleftassoc(self):
        self.assertEqual(self.expression('10 - 3 - 2'),BinaryOp(BinaryOp(Literal(10), '-',Literal(3)),'-', Literal(2)))
    
    def testlogicprec(self):
        self.assertEqual(self.expression('x > 5 && y != 0 || !valid'),BinaryOp(BinaryOp(BinaryOp(Identifier('x'), '>',Literal(5)),'&&', BinaryOp(Identifier('y'),'!=', Literal(0))),'||',UnaryOp('!', Identifier('valid'))))
    
    def testunary(self):
        self.assertEqual(self.expression('-x * 2'),BinaryOp(UnaryOp('-', Identifier('x')), '*', Literal(2)))
    
    def testfunctcall(self):
        self.assertEqual(self.expression('add(5, 3)'),FunctionCall(Identifier('add'), [Literal(5), Literal(3)]))
    
    def testmethodcall(self):
        self.assertEqual(self.expression('dog.speak(5)'),FunctionCall(MemberAccess(Identifier('dog'), 'speak'), [Literal(5)]))

    def testthismember(self):
        self.assertEqual(self.expression('this->age'), MemberAccess(This(), 'age'))

    def testescapedstr(self):
        self.assertEqual(self.expression(r'"Hello\n\"world\""'),Literal('Hello\n"world"'))
    #statements+flow control
    def testvardec(self):
        self.assertEqual(self.parse('int x = 5; std::string name;'),Program([VarDec('int', 'x', Literal(5)), VarDec('string', 'name')]))
    def testassignments(self):
        self.assertEqual(self.parse('x = 10; x += 2;'),Program([Assignment(Identifier('x'), '=', Literal(10)),Assignment(Identifier('x'), '+=', Literal(2))]))

    def testupdates(self):
        self.assertEqual(self.parse('i++; --i;'),Program([UpdSt(Identifier('i'), '++'), UpdSt(Identifier('i'), '--')]))

    def testifelseifelse(self):
        source='if (x > 0) { x = 1; } else if (x == 0) { x = 2; } else { x = 3; }'
        expected=IfSt(BinaryOp(Identifier('x'), '>', Literal(0)),Block([Assignment(Identifier('x'), '=', Literal(1))]),IfSt(BinaryOp(Identifier('x'), '==', Literal(0)),Block([Assignment(Identifier('x'), '=', Literal(2))]),Block([Assignment(Identifier('x'), '=', Literal(3))])))
        self.assertEqual(self.parse(source), Program([expected]))

    def testifwithoutbraces(self):
        self.assertEqual(self.parse('if (true) x++;'),Program([IfSt(Literal(True), Block([UpdSt(Identifier('x'), '++')]))]))

    def testwhile(self):
        self.assertEqual(self.parse('while (x > 0) { x--; }'),Program([WhileSt(BinaryOp(Identifier('x'), '>', Literal(0)),Block([UpdSt(Identifier('x'), '--')]))]))

    def testfor(self):
        expected=ForSt(VarDec('int','i',Literal(0)),BinaryOp(Identifier('i'), '<', Literal(5)),UpdSt(Identifier('i'), '++'),Block([Assignment(Identifier('x'), '+=', Identifier('i'))]))
        self.assertEqual(self.parse('for (int i=0; i<5; i++) { x += i; }'), Program([expected]))

    def testoptionalforparts(self):
        self.assertEqual(self.parse('for (;;) { break; }'),Program([ForSt(None, None, None, Block([BreakSt()]))]))

    def testbreakcontinue(self):
        self.assertEqual(self.parse('while (true) { continue; break; }'),Program([WhileSt(Literal(True), Block([ContinueSt(), BreakSt()]))]))

    def testcomments(self):
        self.assertEqual(self.parse('// Test comment\nint x;'),Program([Comment('Test comment'), VarDec('int', 'x')]))

    def testemptyprog(self):
        self.assertEqual(self.parse(''), Program([]))
    #funct and io
    def testfunctdec(self):
        expected=FunctDec('int', 'add', [Parameter('int', 'a'), Parameter('int', 'b')],Block([ReturnSt(BinaryOp(Identifier('a'), '+', Identifier('b')))]))
        self.assertEqual(self.parse('int add(int a, int b) { return a+b; }'), Program([expected]))

    def testvoidfunct(self):
        self.assertEqual(self.parse('void greet() { return; }'),Program([FunctDec('void', 'greet', [], Block([ReturnSt()]))]))

    def testoutput(self):
        self.assertEqual(self.parse('std::cout << "Result: " << x+2 << std::endl;'),Program([PrintSt([Literal('Result: '),BinaryOp(Identifier('x'), '+', Literal(2)), Endl()])]))

    def testinput(self):
        self.assertEqual(self.parse('std::cin >> x >> dog.age;'),Program([InputSt([Identifier('x'), MemberAccess(Identifier('dog'), 'age')])]))

    def testcompleteprog(self):
        source='#include <iostream>\nusing namespace std;\nint main() { int x; cin >> x; cout << x << endl; return 0; }'
        expected=Program([FunctDec('int', 'main', [], Block([VarDec('int', 'x'), InputSt([Identifier('x')]),PrintSt([Identifier('x'), Endl()]), ReturnSt(Literal(0))]))])
        self.assertEqual(self.parse(source), expected)
    #oop
    def testclassmem(self):
        source='class Dog { private: int age; public: Dog(int a) { this->age = a; } int getAge() { return age; } };'
        expected=ClassDec('Dog', None, [VarDec('int', 'age'),ConstructorDec('Dog', [Parameter('int', 'a')],Block([Assignment(MemberAccess(This(), 'age'), '=', Identifier('a'))])),FunctDec('int', 'getAge', [], Block([ReturnSt(Identifier('age'))]))])
        self.assertEqual(self.parse(source), Program([expected]))

    def testinheriatnceandinit(self):
        source='class Animal { int age; Animal(int a) : age(a) {} }; class Dog : public Animal { string name; Dog(int a, string n) : Animal(a), name(n) {} };'
        expected=Program([ClassDec('Animal', None, [VarDec('int', 'age'),ConstructorDec('Animal', [Parameter('int', 'a')], Block([]),[ConstructorInit('age', [Identifier('a')])])]),ClassDec('Dog', 'Animal', [VarDec('string', 'name'),ConstructorDec('Dog', [Parameter('int', 'a'), Parameter('string', 'n')], Block([]),[ConstructorInit('Animal', [Identifier('a')]),ConstructorInit('name', [Identifier('n')])])])])
        self.assertEqual(self.parse(source), expected)

    def testobjectcreation(self):
        source='class Dog {}; int main() { Dog a; Dog b(5); Dog c = Dog(5); }'
        self.assertEqual(self.parse(source),Program([ClassDec('Dog', None, []),FunctDec('int', 'main', [], Block([VarDec('Dog', 'a', ObjectCreation('Dog', [])),VarDec('Dog', 'b', ObjectCreation('Dog', [Literal(5)])),VarDec('Dog', 'c', ObjectCreation('Dog', [Literal(5)]))]))]))

    def testcustomtypesandmethcalls(self):
        source='class Dog {}; Dog copy(Dog d) { return d; } int main() { Dog dog; dog.speak(); }'
        self.assertEqual(self.parse(source),Program([ClassDec('Dog', None, []),FunctDec('Dog', 'copy', [Parameter('Dog', 'd')], Block([ReturnSt(Identifier('d'))])),FunctDec('int', 'main', [], Block([VarDec('Dog', 'dog', ObjectCreation('Dog', [])),ExprSt(FunctionCall(MemberAccess(Identifier('dog'), 'speak'), []))]))]))
    #syntaxerrors
    def testinvalidexpr(self):
        cases=[('2 + * 3', 'Expected expression'),('(2 + 3', "Expected ')'"),('add(5,)', 'Expected expression')]
        for source, message in cases:
            with self.subTest(source=source):
                with self.assertRaises(ParserError) as context:
                    self.expression(source)
                self.assertEqual(context.exception.message, message)

    def testinvalidst(self):
        cases=[('int x = 5', "Expected ';'"),('int x = ;', 'Expected expression'),('int = 5;', 'Expected IDENTIFIER'),('if (x > 5 { x = 0; }', "Expected ')'"),('while (x > 0) { x--;', "Expected '}'"),('5 = 10;', 'Invalid assignment or update target'),('for (int i=0; i<5; i++ { x++; }', "Expected ')'"),('cout << ;', 'Expected expression'),('cin >> 5;', 'Invalid assignment or update target'),('int add(int a, ) {}', 'Expected data type'),('class Dog { public int age; };', "Expected ':'"),('class Dog { int age;', "Expected '}' in class declaration"),('class Dog {}', "Expected ';'"),('class Dog : public {};', 'Expected IDENTIFIER')]
        for source, message in cases:
            with self.subTest(source=source):
                with self.assertRaises(ParserError) as context:
                    self.parse(source)
                self.assertEqual(context.exception.message, message)

    def testerrpos(self):
        with self.assertRaises(ParserError) as context:
            self.parse('int x = 5;\n  int y = ;')
        self.assertEqual(context.exception.line, 2)
        self.assertEqual(context.exception.column, 11)
        self.assertEqual(context.exception.message, 'Expected expression')


if __name__ == '__main__':
    unittest.main()
