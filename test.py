def factorial(n):
    """Tính giai thừa của n bằng đệ quy."""
    if n == 0 or n == 1:
        return 1
    else:
        return n * factorial(n - 1)

def fibonacci(n):
    """Tính số Fibonacci thứ n bằng đệ quy."""
    if n <= 0:
        return 0
    elif n == 1:
        return 1
    else:
        return fibonacci(n - 1) + fibonacci(n - 2)

if __name__ == "__main__":
    number = 5
    print(f"Giai thừa của {number} là: {factorial(number)}")
    
    steps = 10
    print(f"{steps} số đầu tiên trong dãy Fibonacci:")
    for i in range(steps):
        print(fibonacci(i), end=" ")
    print() # Xuống dòng
