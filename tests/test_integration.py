import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from src.frontend.errors import LexerError, ParserError
from src.main import transpile


class TestTranspilerIntegration(unittest.TestCase):
    def execute(self, source, inputs=None):
        generated_code = transpile(source)
        compile(generated_code, "<generated>", "exec")

        output = StringIO()
        namespace = {"__name__": "__main__"}
        with redirect_stdout(output):
            if inputs is None:
                exec(generated_code, namespace)
            else:
                with patch("builtins.input", side_effect=inputs):
                    exec(generated_code, namespace)
        return generated_code, output.getvalue(), namespace

    def test_basic_program_transpiles_and_executes(self):
        source = """
            #include <iostream>
            using namespace std;

            int main() {
                int x = 5;
                cout << "Value: " << x << endl;
                return 0;
            }
        """

        generated_code, output, _ = self.execute(source)

        self.assertIn("def main():", generated_code)
        self.assertIn("x = 5", generated_code)
        self.assertEqual(output, "Value: 5\n")

    def test_functions_and_control_flow_execute_correctly(self):
        source = """
            #include <iostream>
            using namespace std;

            int add(int left, int right) {
                return left + right;
            }

            int main() {
                int total = 0;
                for (int i = 0; i < 3; i++) {
                    total += i;
                }
                if (total == 3) {
                    total = add(total, 3);
                }
                cout << total << endl;
                return 0;
            }
        """

        generated_code, output, _ = self.execute(source)

        self.assertIn("while i < 3:", generated_code)
        self.assertIn("total = add(total, 3)", generated_code)
        self.assertEqual(output, "6\n")

    def test_classes_inheritance_and_methods_execute_correctly(self):
        source = """
            #include <iostream>
            using namespace std;

            class Animal {
                int age;
                Animal(int value) : age(value) {}
                int getAge() { return age; }
            };

            class Dog : public Animal {
                string name;
                Dog(int age, string value) : Animal(age), name(value) {}
                string getName() { return name; }
            };

            int main() {
                Dog dog(4, "Rex");
                cout << dog.getAge() << " " << dog.getName() << endl;
                return 0;
            }
        """

        generated_code, output, namespace = self.execute(source)

        self.assertIn("class Dog(Animal):", generated_code)
        self.assertIn("super().__init__(age)", generated_code)
        self.assertTrue(issubclass(namespace["Dog"], namespace["Animal"]))
        self.assertEqual(output, "4 Rex\n")

    def test_input_output_and_comments_execute_correctly(self):
        source = """
            #include <iostream>
            using namespace std;

            int main() {
                // Read a value and increment it
                int value;
                cin >> value;
                value++;
                cout << value << endl;
                return 0;
            }
        """

        generated_code, output, _ = self.execute(source, inputs=["20"])

        self.assertIn("# Read a value and increment it", generated_code)
        self.assertIn("value = int(input())", generated_code)
        self.assertEqual(output, "21\n")

    def test_lexical_and_syntax_errors_propagate(self):
        with self.assertRaises(LexerError):
            transpile("#define VALUE 5")

        with self.assertRaises(ParserError):
            transpile("int main() { int value = ; }")


if __name__ == "__main__":
    unittest.main()
