def sumTo(limit):
    total = 0
    i = 1
    while i <= limit:
        total += i
        i += 1
    return total

def main():
    result = sumTo(5)
    if result > 10:
        print('Large total: ', result, sep='')
    else:
        print('Small total: ', result, sep='')
    return 0

if __name__ == "__main__":
    main()
