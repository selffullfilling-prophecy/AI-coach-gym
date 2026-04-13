def caesar_cipher(text, shift):
    """Encrypts a message using the Caesar cipher."""
    result = ""
    for char in text:
        if char.isalpha():
            # Determine if the character is uppercase or lowercase
            start = ord('A') if char.isupper() else ord('a')
            # Shift the character and wrap around the alphabet
            shifted_char = chr((ord(char) - start + shift) % 26 + start)
            result += shifted_char
        else:
            # Keep non-alphabetic characters unchanged
            result += char
    return result

if __name__ == "__main__":
    message = "Hello, World! 123"
    shift_amount = 3
    encrypted = caesar_cipher(message, shift_amount)
    
    print(f"Original: {message}")
    print(f"Shift: {shift_amount}")
    print(f"Encrypted: {encrypted}")
