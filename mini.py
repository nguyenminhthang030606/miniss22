import logging

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

def show_devices(devices_list):
    if not devices_list:
        print("Hệ thống hiện chưa có thiết bị giám sát nào!")
        return
    
    print(f"{'MÃ THIẾT BỊ':<12} | {'VỊ TRÍ PHÂN XƯỞNG':<25} | {'CHỈ SỐ CŨ':>12} | {'CHỈ SỐ MỚI':>12} | {'TRẠNG THÁI':<15}")
    print("-" * 85)
    for d in devices_list:
        print(f"{d['id']:<12} | {d['location']:<25} | {d['old_index']:>12.2f} | {d['new_index']:>12.2f} | {d['status']:<15}")

def update_indices(devices_list):
    device_id = input("Nhập mã thiết bị cần cập nhật chỉ số: ").strip()
    device = next((d for d in devices_list if d['id'] == device_id), None)
    
    if not device:
        print("[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!")
        logger.error("[Lỗi]: Người dùng nhập mã thiết bị không tồn tại")
        return

    while True:
        try:
            old_index = float(input("Nhập chỉ số cũ: "))
            new_index = float(input("Nhập chỉ số mới: "))
            
            if old_index < 0 or new_index < 0:
                print("[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!")
                logger.error("[Lỗi]: Kỹ thuật viên nhập số âm")
                continue
                
            if new_index < old_index:
                print("[Lỗi] (ERR-E02): Số liệu lỗi! Chỉ số mới không được nhỏ hơn chỉ số cũ!")
                logger.error("[Lỗi]: Chỉ số mới nhỏ hơn chỉ số cũ")
                continue
                
            device['old_index'] = old_index
            device['new_index'] = new_index
            print(f"[Thành công]: Đã cập nhật chỉ số cho thiết bị {device_id}")
            logger.info(f"[Thành công]: Đã check-in số liệu cho thiết bị {device_id}")
            break
            
        except ValueError:
            print("[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!")
            logger.error("[Lỗi]: Kỹ thuật viên nhập sai định dạng số tại ô chỉ số điện")

def trigger_overload_alert(devices_list):
    device_id = input("Nhập mã thiết bị cần cập nhật: ").strip()
    device = next((d for d in devices_list if d['id'] == device_id), None)
    
    if not device:
        print("[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!")
        logger.error("[Lỗi]: Người dùng nhập mã thiết bị không tồn tại")
        return
        
    consumption = device['new_index'] - device['old_index']
    if consumption > 5000:
        if device['status'] == "Normal":
            device['status'] = "Overload"
            print(f"[Thành công]: Thiết bị {device_id} đã được chuyển sang trạng thái OVERLOAD")
            logger.warning(f"[Cảnh báo]: Thiết bị {device_id} đã vượt ngưỡng tiêu thụ an toàn, chuyển sang OVERLOAD!")
        else:
            print("[Lỗi] (ERR-E04): Thao tác bị hủy! Thiết bị này đã được kích hoạt trạng thái OVERLOAD từ trước!")
            logger.error("[Lỗi]: Thiết bị đã OVERLOAD từ trước")
    else:
        print(f"[Thành công]: Thiết bị {device_id} vận hành an toàn.")

def calculate_energy_financials(devices_list):
    logger.debug(f"Đang tính toán chi phí năng lượng cho {len(devices_list)} thiết bị")
    if not devices_list:
        return (0.0, 0.0, 0.0)
        
    tong_kwh_tieu_thu = sum(d['new_index'] - d['old_index'] for d in devices_list)
    phan_tram_chiet_khau = 3.0 if tong_kwh_tieu_thu >= 50000 else 0.0
    
    tong_tien = tong_kwh_tieu_thu * 3000
    tong_tien_sau_chiet_khau = tong_tien * (1 - phan_tram_chiet_khau / 100)
    
    return (tong_kwh_tieu_thu, phan_tram_chiet_khau, tong_tien_sau_chiet_khau)

def main():
    devices_list = [
        {"id": "M01", "location": "Mechanical Shop A", "old_index": 1200.0, "new_index": 1200.0, "status": "Normal"},
        {"id": "M02", "location": "Electrical Shop", "old_index": 4500.0, "new_index": 4500.0, "status": "Normal"}
    ]
    
    while True:
        print("\n=== SMART ENERGY MONITOR - PHÒNG CƠ ĐIỆN ===")
        print("1. Xem danh sách thiết bị giám sát")
        print("2. Cập nhật chỉ số điện tiêu thụ (Check-in số liệu)")
        print("3. Kích hoạt trạng thái cảnh báo quá tải")
        print("4. Tính tổng lượng điện & Chi phí năng lượng")
        print("5. Thoát")
        
        try:
            choice = int(input("Vui lòng chọn chức năng (1-5): "))
            
            if choice == 1:
                show_devices(devices_list)
            elif choice == 2:
                update_indices(devices_list)
            elif choice == 3:
                trigger_overload_alert(devices_list)
            elif choice == 4:
                tong_kwh, phan_tram, tong_tien = calculate_energy_financials(devices_list)
                print("-" * 50)
                print(f"Tổng lượng điện tiêu thụ: {tong_kwh:,.2f} kWh")
                print(f"Chiết khấu áp dụng: {phan_tram}%")
                print(f"Tổng tiền thanh toán sau chiết khấu: {tong_tien:,.0f} VND")
                print("-" * 50)
            elif choice == 5:
                break
            else:
                print("[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!")
                logger.error("[Lỗi]: Người dùng nhập số nằm ngoài khoảng 1-5")
                
        except ValueError:
             print("[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!")
             logger.error("[Lỗi]: Kỹ thuật viên nhập sai định dạng tại Menu chính")

if __name__ == "__main__":
    main()