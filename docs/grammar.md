# Supported C++ Grammar

This document defines the C++ subset accepted by the transpiler. The notation is EBNF-like:

- `{ item }` means zero or more repetitions.
- `[ item ]` means an optional item.
- `item_a | item_b` means a choice.
- Terminals are written inside quotes.
- `IDENTIFIER`, `INTEGER`, `FLOAT`, and `STRING` represent lexer token categories.

The transpiler intentionally supports a focused subset of C++ rather than the complete language.

## Lexical Elements

### Identifiers

Identifiers start with a letter or underscore and may continue with letters, digits, or underscores.

```text
IDENTIFIER = (letter | "_") { letter | digit | "_" } ;
```

Examples: `value`, `_count`, `Dog2`.

### Literals

The lexer recognizes:

- Decimal integer literals, such as `0`, `42`, and `2026`.
- Floating-point literals, such as `3.14`, `.5`, `5.`, and `1.2e3`.
- String literals enclosed in double quotes.
- Boolean literals `true` and `false`.

Supported string escape sequences are `\n`, `\t`, `\r`, `\"`, and `\\`.

Character literals and hexadecimal, octal, or binary integer literals are not supported.

### Keywords

```text
int float double bool string void
if else for while return break continue
class public private protected this
cout cin endl
using namespace std
```

`std::string`, `std::cout`, `std::cin`, and `std::endl` are accepted in addition to their unqualified forms.

### Operators

```text
+  -  *  /  %
=  +=  -=  *=  /=  %=
==  !=  <  >  <=  >=
&&  ||  !
++  --
<<  >>
.  ->  ::
```

### Separators

```text
(  )  {  }  ;  ,  :
```

### Comments and Includes

Single-line comments beginning with `//` are preserved in the AST and generated as Python comments.

Valid `#include <...>` and `#include "..."` lines are accepted and ignored because Python does not require the corresponding C++ headers. Other preprocessor directives produce a lexical error.

## Types

```text
primitive-type = "int" | "float" | "double" | "bool" | "string" | "std::string" ;
class-type     = IDENTIFIER ;
type           = primitive-type | class-type ;
return-type    = type | "void" ;
```

A class type becomes available after its class declaration has been parsed.

Python output does not preserve static type annotations. Types are used while parsing declarations and when selecting input conversions:

| C++ type | Generated input conversion |
| --- | --- |
| `int` | `int(input())` |
| `float`, `double` | `float(input())` |
| `bool` | comparison with the lowercase text `true` |
| `string` | `input()` |

## Program Structure

```text
program = {
    using-directive
  | class-declaration
  | function-declaration
  | statement
} EOF ;

using-directive = "using" "namespace" "std" ";" ;
```

Include directives are removed by the lexer before parsing.

## Declarations

### Variables

```text
variable-declaration = type IDENTIFIER [ "=" expression ] ;
```

Examples:

```cpp
int count = 0;
double price = 9.99;
string name;
Dog dog;
Dog other(5);
```

An uninitialized variable is generated with the Python value `None`. A declaration of a known class type creates an object using the corresponding constructor.

### Parameters and Functions

```text
parameter-list       = [ parameter { "," parameter } ] ;
parameter            = type IDENTIFIER ;
function-declaration = return-type IDENTIFIER "(" parameter-list ")" block ;
```

Example:

```cpp
int add(int left, int right) {
    return left + right;
}
```

Default arguments, variadic functions, declarations without a body, and function overloading are not supported.

## Statements

```text
statement = block
          | comment
          | variable-declaration ";"
          | assignment ";"
          | update-statement ";"
          | expression ";"
          | if-statement
          | while-statement
          | for-statement
          | return-statement ";"
          | break-statement
          | continue-statement
          | output-statement ";"
          | input-statement ";" ;

block = "{" { statement } "}" ;
body  = block | statement ;
```

### Assignment and Update

```text
assignment        = assignable assignment-operator expression ;
assignment-operator = "=" | "+=" | "-=" | "*=" | "/=" | "%=" ;
update-statement  = ( "++" | "--" ) assignable
                  | assignable ( "++" | "--" ) ;
assignable        = IDENTIFIER | member-access ;
```

Both prefix and postfix `++` and `--` are accepted as standalone statements. They are generated as `+= 1` and `-= 1`.

### Conditional Statements

```text
if-statement = "if" "(" expression ")" body
               [ "else" ( if-statement | body ) ] ;
```

This supports `if`, `if-else`, and `if-else-if-else` chains, with or without braces around a single statement.

### While Loops

```text
while-statement = "while" "(" expression ")" body ;
```

### For Loops

```text
for-statement = "for" "("
                [ variable-declaration | assignment | update-statement | expression ] ";"
                [ expression ] ";"
                [ assignment | update-statement | expression ]
                ")" body ;
```

All three `for` components are optional. The code generator converts a C++ `for` loop into an initialization followed by a Python `while` loop. A generated update is also performed before a translated `continue` statement.

### Loop Control

```text
break-statement    = "break" ";" ;
continue-statement = "continue" ";" ;
```

### Return

```text
return-statement = "return" [ expression ] ;
```

## Expressions

Expressions are parsed from the lowest precedence level to the highest:

```text
expression     = logical-or ;
logical-or     = logical-and { "||" logical-and } ;
logical-and    = equality { "&&" equality } ;
equality       = comparison { ( "==" | "!=" ) comparison } ;
comparison     = additive { ( "<" | ">" | "<=" | ">=" ) additive } ;
additive       = multiplicative { ( "+" | "-" ) multiplicative } ;
multiplicative = unary { ( "*" | "/" | "%" ) unary } ;
unary          = [ "!" | "+" | "-" ] unary | postfix ;
postfix        = primary { function-call | member-suffix } ;
function-call  = "(" argument-list ")" ;
member-suffix  = ( "." | "->" ) IDENTIFIER ;
argument-list  = [ expression { "," expression } ] ;
primary        = INTEGER
               | FLOAT
               | STRING
               | "true"
               | "false"
               | IDENTIFIER
               | object-creation
               | "this"
               | "(" expression ")" ;
object-creation = class-type "(" argument-list ")" ;
member-access   = postfix member-suffix ;
```

Binary operators are left-associative. Parenthesized source expressions are represented by the AST structure, and the generator adds parentheses where needed to preserve meaning.

Logical operators are translated as follows:

| C++ | Python |
| --- | --- |
| `&&` | `and` |
| `||` | `or` |
| `!` | `not` |

General pointer access through `->` is rejected. Only `this->member` is accepted and translated to `self.member`.

## Input and Output

```text
output-statement = qualified-cout "<<" output-value { "<<" output-value } ;
output-value     = expression | qualified-endl ;
input-statement  = qualified-cin ">>" assignable { ">>" assignable } ;
qualified-cout   = [ "std" "::" ] "cout" ;
qualified-cin    = [ "std" "::" ] "cin" ;
qualified-endl   = [ "std" "::" ] "endl" ;
```

Output values are generated with `print(..., sep="")` to preserve stream concatenation. A trailing `endl` produces a newline; output without `endl` uses `end=""`.

## Classes and Inheritance

```text
class-declaration = "class" IDENTIFIER
                    [ ":" [ access-modifier ] IDENTIFIER ]
                    "{" { class-member } "}" ";" ;

access-modifier = "public" | "private" | "protected" ;
class-member    = comment
                | access-modifier ":"
                | field-declaration ";"
                | constructor-declaration
                | function-declaration ;
field-declaration = variable-declaration ;
```

Access modifiers are accepted syntactically but do not change generated Python visibility.

### Constructors

```text
constructor-declaration = IDENTIFIER "(" parameter-list ")"
                          [ ":" constructor-initializer
                            { "," constructor-initializer } ]
                          block ;
constructor-initializer = IDENTIFIER "(" argument-list ")" ;
```

Field initializers become assignments to `self.field`. A base-class initializer becomes `super().__init__(...)`. If a class has fields but no explicit constructor, the generator creates a default `__init__` method.

Methods receive an implicit Python `self` parameter. References to known fields inside methods are generated as `self.field` unless a local variable or parameter shadows the field.

Example:

```cpp
class Dog : public Animal {
    string name;

    Dog(int age, string value) : Animal(age), name(value) {}

    string getName() {
        return name;
    }
};
```

## Error Handling

Every token stores its source line and column. The frontend raises:

- `LexerError` for invalid characters, unsupported directives, and unterminated strings.
- `ParserError` for malformed expressions, missing separators, invalid assignment targets, and other syntax errors.

Both errors include a meaningful message and the source location.

## Unsupported Constructs

The following C++ features are outside the current grammar:

- General pointers, references, address-of, dereferencing, and pointer arithmetic
- Arrays and array indexing
- Character literals
- Templates and template specialization
- Function and constructor overloading
- Default parameter values
- Multiple inheritance
- Namespaces other than the accepted `std` forms
- Structs, unions, enums, and type aliases
- Exceptions and `try`/`catch`
- Lambdas
- Dynamic allocation with `new` and `delete`
- STL containers, iterators, and algorithms
- `switch`, `do-while`, and range-based `for`
- Preprocessor macros and conditional compilation
- Separate declarations, header files, and multi-file symbol resolution

Programs using unsupported constructs should be rejected rather than silently translated incorrectly.
