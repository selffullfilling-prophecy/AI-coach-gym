def caesar_cipher(text, shift, mode='encrypt'):
    """
    Hàm thực hiện mã hóa hoặc giải mã Caesar.
    
    Args:
        text (str): Văn bản cần xử lý.
        shift (int): Số bước nhảy (khóa).
        mode (str): 'encrypt' để mã hóa (mặc định), 'decrypt' để giải mã.
        
    Returns:
        str: Văn bản đã được xử lý.
    """
    result = ""
    if mode == 'decrypt':
        shift = -shift
    
    for char in text:
        # Chỉ xử lý các chữ cái Latin tiêu chuẩn (A-Z và a-z)
        if 'a' <= char <= 'z':
            result += chr((ord(char) - ord('a') + shift) % 26 + ord('a'))
        elif 'A' <= char <= 'Z':
            result += chr((ord(char) - ord('A') + shift) % 26 + ord('A'))
        else:
            # Giữ nguyên các ký tự tiếng Việt có dấu, khoảng trắng, số, v.v.
            result += char
            
    return result

# --- Chương trình chính ---
if __name__ == "__main__":
    message = "Chào mừng bạn đến với AI thực chiến!"
    key = 3
    
    # Mã hóa
    encrypted_msg = caesar_cipher(message, key, mode='encrypt')
    print(f"Nội dung gốc: {message}")
    print(f"Nội dung mã hóa (key={key}): {encrypted_msg}")
    
    # Giải mã
    decrypted_msg = caesar_cipher(encrypted_msg, key, mode='decrypt')
    print(f"Nội dung giải mã thuw te: {decrypted_msg}")
