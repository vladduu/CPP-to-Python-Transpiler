#include <iostream>
using namespace std;

int sumTo(int limit) {
    int total = 0;
    for (int i = 1; i <= limit; i++) {
        total += i;
    }
    return total;
}

int main() {
    int result = sumTo(5);

    if (result > 10) {
        cout << "Large total: " << result << endl;
    } else {
        cout << "Small total: " << result << endl;
    }

    return 0;
}
