# Lox Tree-Walk Interpreter

A tree-walk interpreter for the [Lox](https://craftinginterpreters.com/) programming language written from scratch in Python (following Part II of Robert Nystrom's *Crafting Interpreters*).

It tokenizes Lox source code, constructs an Abstract Syntax Tree (AST) via recursive-descent parsing, and evaluates expressions and statements at runtime with proper lexical scoping and error reporting.

## Features

- **Lexical Analysis (Scanner):** Tokenizes identifiers, string and numeric literals, operators, and keywords with line-level error tracking.
- **Recursive-Descent Parser:** Parses expressions and statements according to operator precedence and associativity rules, recovering gracefully from syntax errors.
- **AST Representation & Pretty-Printing:** Represents expressions and statements as structured AST nodes with support for AST inspection (`parse` mode).
- **Runtime Evaluation:**
  - Arithmetic, comparison, logical (`and`, `or`), and unary operations
  - Dynamic typing (`number`, `string`, `boolean`, `nil`) with runtime type-checking
  - Global and block-level lexical scoping using chained environment frames
  - Control flow execution (`if` / `else`, `while`, and `for` loops)
  - `print` statements and expression statements

*(Note: Functions, closures, and classes are not implemented in this version.)*

## Usage

### Prerequisites
- Python 3.14+ (no external dependencies required)

### Running the Interpreter
1. **Clone the repository:**
   ```bash
   git clone https://github.com/Deeptanshu-ray/lox-interpreter.git
   cd lox-interpreter
   ```
2. **Execute a Lox source file:**
    ```bash
    python app/main.py run script.lox
    ```
## Examples

### 1. Control Flow & Loops (Fibonacci Sequence)
Save as `fib.lox`:
```lox
// Print the first 10 Fibonacci numbers
var a = 0;
var temp;

for (var b = 1; a < 50; b = temp + b) {
  print a;
  temp = a;
  a = b;
}
```

Run:
```bash
python -m app.main run fib.lox
```

Output:
```text
0
1
1
2
3
5
8
13
21
34
```

### 2. Lexical Scoping & Variable Shadowing
Save as `scope.lox`:
```lox
var a = "global a";
var b = "global b";
{
  var a = "outer a";
  {
    var a = "inner a";
    print a;
    print b;
  }
  print a;
  print b;
}
print a;
print b;
```

Run:
```bash
python -m app.main run scope.lox
```

Output:
```text
inner a
global b
outer a
global b
global a
global b
```
## Error Handling

- **Exit Code `65`:** Lexical or syntax errors (e.g., unterminated strings, unexpected characters, missing semicolons).
- **Exit Code `70`:** Runtime errors (e.g., undefined variables, invalid operand types for arithmetic/comparison operators).

## Acknowledgments

Built following [*Crafting Interpreters*](https://craftinginterpreters.com/) by Robert Nystrom.
