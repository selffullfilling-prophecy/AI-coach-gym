from abc import ABC, abstractmethod

# 1. TÍNH TRỪU TƯỢNG (ABSTRACTION)
# Chúng ta tạo ra một lớp trừu tượng (Base Class) định nghĩa khuôn mẫu chung
# cho tất cả các bộ xử lý số học. Người dùng không thể khởi tạo trực tiếp lớp này.
class NumericProcessor(ABC):
    def __init__(self, value):
        self._value = value  # Thuộc tính được bảo vệ

    @abstractmethod
    def process(self):
        """Phương thức trừu tượng mà các lớp con bắt buộc phải triển khai."""
        pass

    @abstractmethod
    def get_description(self):
        """Mô tả về loại xử lý đang thực hiện."""
        pass

    def get_value(self):
        """Phương thức chung cho tất cả các lớp con."""
        return self._value


# 2. TÍNH KẾ THỪA (INHERITANCE)
# Lớp PrimeProcessor kế thừa lại toàn bộ đặc tính từ NumericProcessor.
class PrimeProcessor(NumericProcessor):
    def __init__(self, value):
        # Gọi hàm khởi tạo của lớp cha
        super().__init__(value)
        # 3. TÍNH ĐÓNG GÓI (ENCAPSULATION)
        # Sử dụng thuộc tính riêng tư (__cache) để lưu trữ kết quả, 
        # hạn chế truy cập trực tiếp từ bên ngoài.
        self.__is_prime_cache = None

    def process(self):
        """Triển khai thuật toán kiểm tra số nguyên tố."""
        if self.__is_prime_cache is not None:
            return self.__is_prime_cache

        n = self.get_value()
        if n <= 1:
            self.__is_prime_cache = False
        elif n <= 3:
            self.__is_prime_cache = True
        elif n % 2 == 0 or n % 3 == 0:
            self.__is_prime_cache = False
        else:
            i = 5
            found = True
            while i * i <= n:
                if n % i == 0 or n % (i + 2) == 0:
                    found = False
                    break
                i += 6
            self.__is_prime_cache = found
        
        return self.__is_prime_cache

    def get_description(self):
        return f"Kiểm tra xem số {self._value} có phải là số nguyên tố hay không."


# 2. TÍNH KẾ THỪA (Tiếp tục)
# Một lớp khác kế thừa từ NumericProcessor để minh họa tính đa hình.
class FactorProcessor(NumericProcessor):
    def __init__(self, value):
        super().__init__(value)
        self.__factors = []

    def process(self):
        """Triển khai thuật toán tìm ước số."""
        n = self.get_value()
        factors = []
        for i in range(1, int(n**0.5) + 1):
            if n % i == 0:
                factors.append(i)
                if i*i != n:
                    factors.append(n // i)
        self.__factors = sorted(factors)
        return self.__factors

    def get_description(self):
        return f"Tìm các ước số của số {self._value}."


# 4. TÍNH ĐA HÌNH (POLYMORPHISM)
# Chúng ta có thể sử dụng cùng một phương thức 'execute_processing' cho các đối tượng khác nhau.
def execute_processing(processor: NumericProcessor):
    print(f"\n--- Đang thực thi: {processor.get_description()} ---")
    result = processor.process()
    print(f"Kết quả xử lý: {result}")


if __name__ == "__main__":
    # Minh họa sử dụng các tính chất OOP
    number_to_test = 29
    
    # Khởi tạo các đối tượng từ các lớp khác nhau (Cùng lớp cha)
    prime_checker = PrimeProcessor(number_to_test)
    factor_finder = FactorProcessor(number_to_test)

    # Sử dụng tính Đa hình: Truyền các đối tượng khác nhau vào cùng một hàm
    processors = [prime_checker, factor_finder]

    print("==========================================")
    print("DEMO 4 TÍNH CHẤT OOP TRONG PYTHON")
    print("==========================================")

    for p in processors:
        execute_processing(p)

    # Minh họa tính Đóng gói: Không thể truy cập trực tiếp __is_prime_cache
    print("\n--- Kiểm tra tính Đóng gói ---")
    try:
        print(prime_checker.__is_prime_cache)
    except AttributeError:
        print("Không thể truy cập trực tiếp thuộc tính private '__is_prime_cache' từ bên ngoài lớp.")

    # Thử nghiệm với một số khác
    another_num = 15
    p2 = PrimeProcessor(another_num)
    f2 = FactorProcessor(another_num)
    
    for p in [p2, f2]:
        execute_processing(p)

    print("\n==========================================")
    print("HOÀN THÀNH BÀI TẬP OOP")
    print("==========================================")
