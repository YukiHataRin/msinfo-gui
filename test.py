# system_monitor.py
import psutil
import pynvml
import time

def bytes_to_gb(bytes_value):
    """將 bytes 轉換為 GB"""
    return bytes_value / (1024**3)

def get_cpu_info():
    print("="*20, "CPU 資訊 (Central Processing Unit)", "="*20)
    print(f"  邏輯核心數：{psutil.cpu_count(logical=True)}")
    print(f"  物理核心數：{psutil.cpu_count(logical=False)}")
    # 測量 1 秒內的平均使用率以獲得較準確的數值
    print("  正在偵測 CPU 使用率...")
    total_usage = psutil.cpu_percent(interval=1)
    per_cpu_usage = psutil.cpu_percent(interval=None, percpu=True)
    print(f"  總體 CPU 使用率：{total_usage}%")
    print(f"  各核心 CPU 使用率：{per_cpu_usage}")
    print("\n")


def get_ram_info():
    print("="*20, "記憶體資訊 (RAM)", "="*20)
    mem = psutil.virtual_memory()
    print(f"  總記憶體：{bytes_to_gb(mem.total):.2f} GB")
    print(f"  可用記憶體：{bytes_to_gb(mem.available):.2f} GB")
    print(f"  已使用記憶體：{bytes_to_gb(mem.used):.2f} GB ({mem.percent}%)")
    print("\n")

def get_disk_info():
    print("="*20, "硬碟資訊 (Disk)", "="*20)
    partitions = psutil.disk_partitions()
    for partition in partitions:
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            print(f"  --- 硬碟: {partition.device} ({partition.mountpoint}) ---")
            print(f"    總容量：{bytes_to_gb(usage.total):.2f} GB")
            print(f"    已使用：{bytes_to_gb(usage.used):.2f} GB")
            print(f"    使用率：{usage.percent}%")
        except PermissionError:
            print(f"  無法存取硬碟: {partition.device}")
    print("\n")

def get_gpu_info():
    print("="*20, "圖形處理器資訊 (GPU)", "="*20)
    try:
        pynvml.nvmlInit()
        device_count = pynvml.nvmlDeviceGetCount()
        if device_count == 0:
            print("  找不到任何 NVIDIA GPU。")
            return

        for i in range(device_count):
            handle = pynvml.nvmlDeviceGetHandleByIndex(i)
            gpu_name = pynvml.nvmlDeviceGetName(handle)
            mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)

            print(f"  --- GPU {i}: {gpu_name} ---")
            print(f"    GPU 使用率：{util.gpu}%")
            print(f"    溫度：{temp}°C")
            print(f"    顯示卡記憶體 (VRAM) 使用率：{(mem_info.used / mem_info.total) * 100:.2f}%")
            print(f"      總容量：{bytes_to_gb(mem_info.total):.2f} GB")
            print(f"      已使用：{bytes_to_gb(mem_info.used):.2f} GB")

    except pynvml.NVMLError:
        print("  無法獲取 NVIDIA GPU 資訊。可能是驅動程式問題或您並非使用 NVIDIA 顯示卡。")
    finally:
        try:
            pynvml.nvmlShutdown()
        except (NameError, pynvml.NVMLError):
            pass
    print("\n")


if __name__ == "__main__":
    print("正在收集您的系統資訊...\n")
    get_cpu_info()
    get_ram_info()
    get_disk_info()
    get_gpu_info()