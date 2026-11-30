#include <iostream>
using namespace std;

class Animal {
    int age;

public:
    Animal(int value) : age(value) {}

    int getAge() {
        return age;
    }
};

class Dog : public Animal {
    string name;

public:
    Dog(int age, string value) : Animal(age), name(value) {}

    string getName() {
        return name;
    }
};

int main() {
    Dog dog(4, "Rex");
    cout << dog.getName() << " is " << dog.getAge() << " years old" << endl;
    return 0;
}
