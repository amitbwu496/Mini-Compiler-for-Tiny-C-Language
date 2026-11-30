
import re

# STEP 1: LEXICAL ANALYSIS
def lexer(code):
    pattern = r'\s+|\d+|[a-zA-Z_]\w*|[+\-*/=();]'
    tokens = []

    for match in re.finditer(pattern, code):
        token = match.group()

        if token.isspace():
            continue

        tokens.append(token)

    # Check for invalid characters
    cleaned = re.sub(pattern, '', code)
    if cleaned:
        raise SyntaxError("Invalid character: " + cleaned[0])

    return tokens


# STEP 2: SYNTAX ANALYSIS
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def eat(self, expected=None):
        token = self.peek()

        if token is None:
            raise SyntaxError("Unexpected end of code")

        if expected is not None and token != expected:
            raise SyntaxError(f"Expected {expected}, got {token}")

        self.pos += 1
        return token

    def expression(self):
        node = self.term()

        while self.peek() in ('+', '-'):
            op = self.eat()
            right = self.term()
            node = (op, node, right)

        return node

    def term(self):
        node = self.factor()

        while self.peek() in ('*', '/'):
            op = self.eat()
            right = self.factor()
            node = (op, node, right)

        return node

    def factor(self):
        token = self.peek()

        if token == '(':
            self.eat('(')
            node = self.expression()
            self.eat(')')
            return node

        if token and token.isdigit():
            return int(self.eat())

        if token and re.fullmatch(r'[a-zA-Z_]\w*', token):
            return self.eat()

        raise SyntaxError(f"Invalid expression near {token}")

    def program(self):
        statements = []

        while self.peek() is not None:

            if self.peek() == 'int':
                self.eat('int')
                name = self.eat()

                if not re.fullmatch(r'[a-zA-Z_]\w*', name):
                    raise SyntaxError("Invalid variable name")

                self.eat('=')
                expr = self.expression()
                self.eat(';')

                statements.append(('declare', name, expr))

            elif self.peek() == 'print':
                self.eat('print')
                self.eat('(')
                expr = self.expression()
                self.eat(')')
                self.eat(';')

                statements.append(('print', expr))

            else:
                name = self.eat()

                if not re.fullmatch(r'[a-zA-Z_]\w*', name):
                    raise SyntaxError("Invalid statement")

                self.eat('=')
                expr = self.expression()
                self.eat(';')

                statements.append(('assign', name, expr))

        return statements


# STEP 3: SEMANTIC ANALYSIS
# STEP 4: INTERMEDIATE CODE GENERATION
def compile_program(statements):
    symbols = {}
    intermediate_code = []
    output = []
    temp_count = 0

    def generate(node):
        nonlocal temp_count

        if isinstance(node, int):
            return str(node), node

        if isinstance(node, str):
            if node not in symbols:
                raise NameError(f"Undeclared variable: {node}")

            return node, symbols[node]

        op, left, right = node

        left_code, a = generate(left)
        right_code, b = generate(right)

        if op == '+':
            value = a + b
        elif op == '-':
            value = a - b
        elif op == '*':
            value = a * b
        elif op == '/':
            if b == 0:
                raise ZeroDivisionError("Division by zero")
            value = a // b

        temp_count += 1
        temp = f"t{temp_count}"

        intermediate_code.append(
            f"{temp} = {left_code} {op} {right_code}"
        )

        return temp, value

    for statement in statements:
        kind = statement[0]

        if kind == 'declare':
            name, expr = statement[1], statement[2]

            if name in symbols:
                raise NameError(f"Variable already declared: {name}")

            code, value = generate(expr)
            symbols[name] = value
            intermediate_code.append(f"{name} = {code}")

        elif kind == 'assign':
            name, expr = statement[1], statement[2]

            if name not in symbols:
                raise NameError(f"Undeclared variable: {name}")

            code, value = generate(expr)
            symbols[name] = value
            intermediate_code.append(f"{name} = {code}")

        elif kind == 'print':
            code, value = generate(statement[1])
            output.append(value)
            intermediate_code.append(f"PRINT {code}")

    return symbols, intermediate_code, output


# STEP 5: MAIN PROGRAM
def main():
    try:
        with open("input.tc", "r") as file:
            source = file.read()

        print("========== MINI COMPILER ==========")

        print("\nSOURCE CODE:")
        print(source)

        # Lexical Analysis
        tokens = lexer(source)
        print("\n1. LEXICAL ANALYSIS")
        print("Tokens:", tokens)

        # Syntax Analysis
        parser = Parser(tokens)
        tree = parser.program()

        print("\n2. SYNTAX ANALYSIS")
        print("Syntax is correct!")

        # Semantic Analysis and Intermediate Code
        symbols, code, output = compile_program(tree)

        print("\n3. SEMANTIC ANALYSIS")
        print("Semantic checking successful!")
        print("Symbol Table:", symbols)

        print("\n4. INTERMEDIATE CODE GENERATION")
        for line in code:
            print(line)

        # Execution
        print("\n5. PROGRAM OUTPUT")
        for value in output:
            print(value)

        print("\nCOMPILATION SUCCESSFUL!")

    except Exception as error:
        print("\nCOMPILATION ERROR:", error)


if __name__ == "__main__":
    main()
