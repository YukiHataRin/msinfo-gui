from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import psutil
import pynvml
import socket # --- 修改點 1: 匯入 socket 模組 ---

# 初始化 FastAPI 應用
app = FastAPI(
    title="System Hardware Monitor API",
    description="一個透過 API 提供 CPU, GPU, RAM, Disk 以及網路連接埠即時資訊的服務。",
    version="1.3.1", # 版本更新
)

# 設定允許的來源
origins = [
    "https://msinfo.fclinlab.com",
    "http://localhost",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8001",      # --- 新增: 允許 8001 port ---
    "http://127.0.0.1:8001",     # --- 新增: 允許 8001 port ---
]

# 將 CORS 中介軟體加入到您的應用中
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Helper Function ---
def bytes_to_gb(bytes_value: int) -> float:
    """將 bytes 轉換為 GB"""
    return round(bytes_value / (1024**3), 2)

# --- Data Fetching Functions (以下程式碼保持不變) ---

def get_cpu_info():
    """獲取 CPU 資訊"""
    return {
        "logical_cores": psutil.cpu_count(logical=True),
        "physical_cores": psutil.cpu_count(logical=False),
        "total_usage_percent": psutil.cpu_percent(interval=1),
        "per_core_usage_percent": psutil.cpu_percent(interval=None, percpu=True),
        "current_frequency_mhz": psutil.cpu_freq().current
    }

def get_ram_info():
    """獲取 RAM 資訊"""
    mem = psutil.virtual_memory()
    return {
        "total_gb": bytes_to_gb(mem.total),
        "available_gb": bytes_to_gb(mem.available),
        "used_gb": bytes_to_gb(mem.used),
        "usage_percent": mem.percent,
    }

def get_disk_info():
    """獲取所有實體硬碟分割區 (nvme, sda) 的資訊"""
    partitions_info = []
    partitions = psutil.disk_partitions()
    for partition in partitions:
        if 'nvme' in partition.device or 'sda' in partition.device:
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                partitions_info.append({
                    "device": partition.device,
                    "mountpoint": partition.mountpoint,
                    "filesystem_type": partition.fstype,
                    "total_gb": bytes_to_gb(usage.total),
                    "used_gb": bytes_to_gb(usage.used),
                    "free_gb": bytes_to_gb(usage.free),
                    "usage_percent": usage.percent,
                })
            except PermissionError:
                continue
    return partitions_info

def get_gpu_info():
    """獲取 NVIDIA GPU 資訊"""
    try:
        pynvml.nvmlInit()
        device_count = pynvml.nvmlDeviceGetCount()
        if device_count == 0:
            return {"status": "success", "message": "找不到任何 NVIDIA GPU。"}

        gpus_info = []
        for i in range(device_count):
            handle = pynvml.nvmlDeviceGetHandleByIndex(i)
            mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
            
            gpus_info.append({
                "gpu_index": i,
                "name": pynvml.nvmlDeviceGetName(handle),
                "utilization_percent": util.gpu,
                "temperature_celsius": temp,
                "vram_total_gb": bytes_to_gb(mem_info.total),
                "vram_used_gb": bytes_to_gb(mem_info.used),
                "vram_usage_percent": round((mem_info.used / mem_info.total) * 100, 2),
            })
        
        pynvml.nvmlShutdown()
        return {"status": "success", "data": gpus_info}
    except pynvml.NVMLError as error:
        return {
            "status": "error", 
            "message": f"無法獲取 NVIDIA GPU 資訊。請確認驅動已安裝或您使用的是 NVIDIA 顯示卡。錯誤: {error}"
        }

# --- API Endpoints ---

@app.get("/", summary="獲取所有系統硬體資訊")
async def get_all_info():
    """
    一個請求即可獲取 CPU, RAM, Disk 和 GPU 的完整資訊。
    """
    return {
        "cpu": get_cpu_info(),
        "ram": get_ram_info(),
        "disk": get_disk_info(),
        "gpu": get_gpu_info(),
    }

@app.get("/cpu", summary="獲取 CPU 資訊")
async def read_cpu_info():
    return get_cpu_info()

@app.get("/ram", summary="獲取記憶體 (RAM) 資訊")
async def read_ram_info():
    return get_ram_info()

@app.get("/disk", summary="獲取硬碟資訊")
async def read_disk_info():
    return get_disk_info()

@app.get("/gpu", summary="獲取 GPU 資訊")
async def read_gpu_info():
    return get_gpu_info()

@app.get("/ports/occupied", summary="獲取被佔用的網路連接埠 (Occupied Ports)")
async def read_occupied_ports():
    occupied_ports = []
    for conn in psutil.net_connections(kind='inet'):
        if conn.status == psutil.CONN_LISTEN:
            process_info = {
                "port": conn.laddr.port,
                # --- 修改點 2: 使用 socket.SOCK_STREAM ---
                "protocol": "TCP" if conn.type == socket.SOCK_STREAM else "UDP",
                "status": conn.status,
                "pid": conn.pid,
                "process_name": "N/A"
            }
            if conn.pid:
                try:
                    p = psutil.Process(conn.pid)
                    process_info["process_name"] = p.name()
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            occupied_ports.append(process_info)
            
    return {"occupied_ports": occupied_ports}

