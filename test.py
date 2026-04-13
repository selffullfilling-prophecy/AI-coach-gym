from abc import ABC, abstractmethod
from datetime import datetime
import json

# =========================================================================
# 1. TÍNH TRỪU TƯỢNG (ABSTRACTION)
# =========================================================================
# Lớp SmartDevice đóng vai trò là một "Concept" chung cho tất cả thiết bị.
# Không ai có thể tạo ra một "Thiết bị thông minh" chung chung mà phải là một loại cụ thể.
class SmartDevice(ABC):
    def __init__(self, device_id: str, name: str, brand: str):
        self._device_id = device_id      # Protected attribute
        self._name = name                # Protected attribute
        self._brand = brand              # Protected attribute
        self._is_on = False              # Trạng thái thiết bị
        self._creation_time = datetime.now()

    @abstractmethod
    def toggle_power(self):
        """Mọi thiết bị đều phải có khả năng bật/tắt nhưng cách thực hiện khác nhau."""
        pass

    @abstractmethod
    def get_status(self) -> str:
        """Trả về trạng thái chi tiết của thiết bị dưới dạng văn bản."""
        pass

    @abstractmethod
    def run_diagnostic(self):
        """Kiểm tra sức khỏe thiết bị."""
        pass

    # Phương thức cụ thể dùng chung cho tất cả
    def get_info(self):
        return f"[{self._device_id}] {self._name} (Hãng: {self._brand})"


# =========================================================================
# 2. TÍNH KẾ THỪA (INHERITANCE) & 3. TÍNH ĐÓNG GÓI (ENCAPSULATION)
# =========================================================================

class LightingSystem(SmartDevice):
    def __init__(self, device_id: str, name: str, brand: str, brightness: int = 50):
        super().__init__(device_id, name, brand)
        # Đóng gói: brightness được giới hạn từ 0-100
        self.__brightness = brightness 
        self.__color_temp = 4000  # Kelvin (Ánh sáng trung tính)

    def toggle_power(self):
        self._is_on = not self._is_on
        status = "BẬT" if self._is_on else "TẮT"
        print(f"Đèn '{self._name}' đã chuyển sang trạng thái: {status}")

    def adjust_brightness(self, level: int):
        if 0 <= level <= 100:
            self.__brightness = level
            print(f"Đã điều chỉnh độ sáng đèn '{self._name}' thành {level}%")
        else:
            print("Lỗi: Độ sáng phải nằm trong khoảng 0-100.")

    def get_status(self) -> str:
        pwr = "ON" if self._is_on else "OFF"
        return f"Đèn: {pwr} | Độ sáng: {self.__brightness}% | Màu sắc: {self.__color_temp}K"

    def run_diagnostic(self):
        print(f"--- Đang kiểm tra hệ thống đèn {self._name} ---")
        print("- Kiểm tra bóng LED: OK")
        print("- Kiểm tra kết nối Zigbee: OK")


class ClimateControl(SmartDevice):
    def __init__(self, device_id: str, name: str, brand: str):
        super().__init__(device_id, name, brand)
        self.__target_temp = 24.0
        self.__current_temp = 28.5
        self.__mode = "Cool"

    def toggle_power(self):
        self._is_on = not self._is_on
        action = "khởi động" if self._is_on else "ngừng hoạt động"
        print(f"Hệ thống điều hòa {self._name} đang {action}...")

    def set_temperature(self, temp: float):
        if 16.0 <= temp <= 30.0:
            self.__target_temp = temp
            print(f"Nhiệt độ mục tiêu đặt thành: {temp}°C")
        else:
            print("Cảnh báo: Nhiệt độ ngoài phạm vi hoạt động (16-30°C)")

    def get_status(self) -> str:
        state = "CHẠY" if self._is_on else "DỪNG"
        return f"Điều hòa: {state} | Hiện tại: {self.__current_temp}°C | Mục tiêu: {self.__target_temp}°C"

    def run_diagnostic(self):
        print(f"--- Đang kiểm tra điều hòa {self._name} ---")
        print("- Kiểm tra máy nén: Hoạt động tốt")
        print("- Lọc gió: Cần vệ sinh sau 30 ngày")


class SecurityCamera(SmartDevice):
    def __init__(self, device_id: str, name: str, brand: str):
        super().__init__(device_id, name, brand)
        self.__is_recording = False
        self.__storage_used = "45GB / 128GB"
        self.__secure_key = "SECURE_HASH_9912" # Thông tin nhạy cảm được đóng gói

    def toggle_power(self):
        if not self._is_on:
            print(f"Camera {self._name} đang quét môi trường và kích hoạt bảo mật...")
            self._is_on = True
            self.__is_recording = True
        else:
            print(f"Camera {self._name} đang tắt và lưu trữ dữ liệu cuối...")
            self._is_on = False
            self.__is_recording = False

    def get_status(self) -> str:
        rec = "ĐANG GHI" if self.__is_recording else "NGỪNG"
        return f"Camera: {rec} | Dung lượng: {self.__storage_used}"

    def run_diagnostic(self):
        print(f"--- Đang phân tích camera {self._name} ---")
        print("- Cảm biến hồng ngoại: Hoạt động")
        print("- Kết nối máy chủ lưu trữ: Ổn định (Ping 20ms)")

# =========================================================================
# 4. TÍNH ĐA HÌNH (POLYMORPHISM) & QUẢN LÝ TỔNG THỂ
# =========================================================================

class SmartHomeHub:
    """Lớp quản lý đóng vai trò như bộ não điều khiển mọi thiết bị."""
    def __init__(self, home_name: str):
        self.home_name = home_name
        self.__devices = [] # Danh sách chứa các thiết bị (Đa hình)

    def add_device(self, device: SmartDevice):
        self.__devices.append(device)
        print(f"Đã thêm thiết bị mới vào nhà: {device.get_info()}")

    def show_all_devices(self):
        print(f"\n--- DANH SÁCH THIẾT BỊ TRONG NHÀ: {self.home_name} ---")
        for idx, dev in enumerate(self.__devices, 1):
            # Tính đa hình thể hiện ở việc gọi cùng một phương thức get_status()
            # nhưng mỗi lớp con trả về kết quả định dạng khác nhau.
            print(f"{idx}. {dev.get_info()}")
            print(f"   Trạng thái: {dev.get_status()}")

    def maintenance_mode(self):
        print("\n--- BẮT ĐẦU CHẾ ĐỘ BẢO TRÌ TOÀN HỆ THỐNG ---")
        for dev in self.__devices:
            dev.run_diagnostic()

    def turn_off_everything(self):
        print("\n--- ĐANG TẮT TẤT CẢ THIẾT BỊ ĐỂ TIẾT KIỆM ĐIỆN ---")
        for dev in self.__devices:
            if dev._is_on:
                dev.toggle_power()


# =========================================================================
# CHƯƠNG TRÌNH CHÍNH
# =========================================================================

if __name__ == "__main__":
    print("==============================================================")
    print("      HỆ THỐNG QUẢN LÝ NHÀ THÔNG MINH - SMART HOME 4.0        ")
    print("==============================================================")

    # Khởi tạo trung tâm điều khiển
    my_hub = SmartHomeHub("Biệt thự VinUni")

    # Tạo các thiết bị (Demonstrating objects of different subclasses)
    living_room_light = LightingSystem("LGT001", "Đèn Phòng Khách", "Philips Hue", 80)
    bedroom_ac = ClimateControl("AC992", "Điều hòa Phòng Ngủ", "Daikin")
    front_door_cam = SecurityCamera("CAM404", "Camera Cửa Trước", "Xiaomi")

    # Thêm vào hệ thống
    my_hub.add_device(living_room_light)
    my_hub.add_device(bedroom_ac)
    my_hub.add_device(front_door_cam)

    # Thao tác điều khiển
    print("\n--- Thao tác người dùng ---")
    living_room_light.toggle_power()
    living_room_light.adjust_brightness(100)
    
    bedroom_ac.toggle_power()
    bedroom_ac.set_temperature(22.5)
    
    # Hiển thị trạng thái đa hình
    my_hub.show_all_devices()

    # Chạy bảo trì
    my_hub.maintenance_mode()

    # Tắt tất cả
    my_hub.turn_off_everything()

    print("\n==============================================================")
    print("              HỆ THỐNG ĐÃ SẴN SÀNG VÀ BẢO MẬT                 ")
    print("==============================================================")
