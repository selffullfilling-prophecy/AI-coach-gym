import math
from abc import ABC, abstractmethod

# =========================================================================
# 1. TÍNH TRỪU TƯỢNG (ABSTRACTION)
# =========================================================================
class MLMetric(ABC):
    """Lớp trừu tượng định nghĩa các chuẩn đo lường trong Machine Learning."""
    
    @abstractmethod
    def calculate(self, y_true, y_pred):
        """Phương thức bắt buộc phải triển khai để tính toán giá trị."""
        pass

    @abstractmethod
    def get_name(self):
        """Trả về tên của độ đo."""
        pass


# =========================================================================
# 2. TÍNH KẾ THỪA (INHERITANCE) & 3. TÍNH ĐÓNG GÓI (ENCAPSULATION)
# =========================================================================

class LossMetric(MLMetric):
    """Lớp cơ sở cho các hàm mất mát (Loss Functions)."""
    def __init__(self):
        # Đóng gói: Lưu trữ lịch sử tính toán (private)
        self.__history = []

    def _save_to_history(self, value):
        self.__history.append(value)

    def get_history(self):
        return self.__history


class MSE(LossMetric):
    """Mean Squared Error (Sai số bình phương trung bình)."""
    def get_name(self):
        return "Mean Squared Error (MSE)"

    def calculate(self, y_true, y_pred):
        if len(y_true) != len(y_pred):
            raise ValueError("Độ dài hai mảng phải bằng nhau.")
        
        n = len(y_true)
        squared_errors = [(y_t - y_p) ** 2 for y_t, y_p in zip(y_true, y_pred)]
        mse_value = sum(squared_errors) / n
        
        self._save_to_history(mse_value)
        return mse_value


class MAE(LossMetric):
    """Mean Absolute Error (Sai số tuyệt đối trung bình)."""
    def get_name(self):
        return "Mean Absolute Error (MAE)"

    def calculate(self, y_true, y_pred):
        if len(y_true) != len(y_pred):
            raise ValueError("Độ dài hai mảng phải bằng nhau.")
        
        n = len(y_true)
        absolute_errors = [abs(y_t - y_p) for y_t, y_p in zip(y_true, y_pred)]
        mae_value = sum(absolute_errors) / n
        
        self._save_to_history(mae_value)
        return mae_value


class DistanceMetric(MLMetric):
    """Lớp cơ sở cho các độ đo khoảng cách."""
    def get_name(self):
        return "Khoảng cách cơ bản"

    def calculate(self, point1, point2):
        pass


class EuclideanDistance(DistanceMetric):
    """Tính khoảng cách Euclid giữa hai điểm (vector)."""
    def get_name(self):
        return "Euclidean Distance"

    def calculate(self, p1, p2):
        if len(p1) != len(p2):
            raise ValueError("Hai vector phải có cùng số chiều.")
        
        squared_diff = [(a - b) ** 2 for a, b in zip(p1, p2)]
        distance = math.sqrt(sum(squared_diff))
        return distance


# =========================================================================
# 4. TÍNH ĐA HÌNH (POLYMORPHISM)
# =========================================================================

def print_metric_result(metric: MLMetric, data1, data2):
    """Hàm minh họa tính đa hình: Chấp nhận bất kỳ object nào kế thừa từ MLMetric."""
    result = metric.calculate(data1, data2)
    print(f"--- {metric.get_name()} ---")
    print(f"Dữ liệu 1: {data1}")
    print(f"Dữ liệu 2: {data2}")
    print(f"Kết quả: {result:.4f}\n")


# =========================================================================
# CHƯƠNG TRÌNH CHÍNH
# =========================================================================

if __name__ == "__main__":
    print("==============================================================")
    print("      MÔ PHỎNG CÁC PHÉP TOÁN MACHINE LEARNING CƠ BẢN          ")
    print("==============================================================")

    # 1. Kiểm tra các hàm Loss (Dành cho Regression)
    actual    = [3.0, -0.5, 2.0, 7.0]
    predicted = [2.5, 0.0, 2.1, 7.8]

    mse_calc = MSE()
    mae_calc = MAE()

    print_metric_result(mse_calc, actual, predicted)
    print_metric_result(mae_calc, actual, predicted)

    # 2. Kiểm tra khoảng cách (Dành cho Clustering/KNN)
    vector_a = [1, 2, 3]
    vector_b = [4, 5, 6]

    euclid_calc = EuclideanDistance()
    print_metric_result(euclid_calc, vector_a, vector_b)

    # 3. Minh họa tính Đóng gói: Xem lịch sử của MSE
    # Giả sử ta tính MSE thêm một lần nữa với dữ liệu khác
    mse_calc.calculate([10, 20], [11, 19])
    
    print("--- Lịch sử các giá trị MSE đã tính toán ---")
    print(f"Lịch sử: {mse_calc.get_history()}")

    print("\n==============================================================")
    print("              HOÀN THÀNH DEMO ML MATH TOOLS                   ")
    print("==============================================================")
