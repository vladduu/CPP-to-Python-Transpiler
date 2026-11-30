class Animal:
    def __init__(self, value):
        self.age = value

    def getAge(self):
        return self.age

class Dog(Animal):
    def __init__(self, age, value):
        super().__init__(age)
        self.name = value

    def getName(self):
        return self.name

def main():
    dog = Dog(4, 'Rex')
    print(dog.getName(), ' is ', dog.getAge(), ' years old', sep='')
    return 0

if __name__ == "__main__":
    main()
