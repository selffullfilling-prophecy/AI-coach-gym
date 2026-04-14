def factorial(n):
    """Return n! using recursion."""
    if n < 0:
        raise ValueError("factorial is undefined for negative integers")
    if n in (0, 1):
        return 1
    return n * factorial(n - 1)


def fibonacci(n):
    """Return the nth Fibonacci number using recursion."""
    if n <= 0:
        return 0
    if n == 1:
        return 1
    return fibonacci(n - 1) + fibonacci(n - 2)


if __name__ == "__main__":
    number = 5
    print(f"Factorial of {number}: {factorial(number)}")

    steps = 10
    print(f"First {steps} Fibonacci numbers:")
    for i in range(steps):
        print(fibonacci(i), end=" ")
    print()

