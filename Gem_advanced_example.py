"""
SECS/GEM 進階範例：設備與主機的完整通訊模擬
包含更多 SECS 訊息類型和 GEM 狀態管理
"""

import time
from enum import Enum
from typing import Dict, List, Any


class EquipmentState(Enum):
    """設備狀態 (GEM E5 定義)"""
    EQUIPMENT_OFFLINE = 1
    ATTEMPT_ONLINE = 2
    HOST_OFFLINE = 3
    ONLINE_LOCAL = 4
    ONLINE_REMOTE = 5


class ProcessState(Enum):
    """製程狀態"""
    IDLE = 1
    SETUP = 2
    EXECUTING = 3
    PAUSE = 4


class ControlState(Enum):
    """控制狀態"""
    EQUIPMENT_OFFLINE = 1
    ATTEMPT_ONLINE = 2
    HOST_OFFLINE = 3
    ONLINE_LOCAL = 4
    ONLINE_REMOTE = 5


class SecsItem:
    """SECS 資料項目的簡化表示"""
    
    def __init__(self, format_code: str, value: Any):
        self.format_code = format_code  # A=ASCII, L=List, U4=Unsigned 4-byte, etc.
        self.value = value
    
    def __repr__(self):
        if self.format_code == "L":
            return f"<L[{len(self.value)}] {self.value}>"
        elif self.format_code == "A":
            return f'<A "{self.value}">'
        else:
            return f"<{self.format_code} {self.value}>"


class SecsMessageSimple:
    """簡化的 SECS 訊息表示 (用於展示)"""
    
    def __init__(self, stream: int, function: int, wait: bool = False):
        self.stream = stream
        self.function = function
        self.wait = wait
        self.items: List[SecsItem] = []
    
    def add(self, format_code: str, value: Any):
        """新增資料項目"""
        self.items.append(SecsItem(format_code, value))
        return self
    
    def __repr__(self):
        w = "W" if self.wait else ""
        return f"S{self.stream}F{self.function}{w}"
    
    def display(self, prefix: str = ""):
        """顯示訊息內容"""
        print(f"{prefix}{self}")
        for item in self.items:
            print(f"{prefix}  {item}")


class GemEquipment:
    """GEM 設備模擬器"""
    
    def __init__(self, equipment_id: str, model: str):
        self.equipment_id = equipment_id
        self.model = model
        self.software_version = "1.0.0"
        
        # GEM 狀態
        self.equipment_state = EquipmentState.EQUIPMENT_OFFLINE
        self.control_state = ControlState.EQUIPMENT_OFFLINE
        self.process_state = ProcessState.IDLE
        
        # 設備變數
        self.status_variables: Dict[int, Any] = {
            1: "IDLE",              # SVID 1: 設備狀態
            2: 25.5,                # SVID 2: 溫度
            3: 100,                 # SVID 3: 壓力
            4: 0,                   # SVID 4: 已處理晶圓數
            5: equipment_id,        # SVID 5: 設備 ID
        }
        
        # 事件
        self.events: Dict[int, str] = {
            1001: "Equipment Online",
            1002: "Equipment Offline",
            2001: "Process Started",
            2002: "Process Completed",
            3001: "Alarm Occurred",
            3002: "Alarm Cleared",
        }
        
        # 鬧鈴
        self.alarms: List[Dict] = []
    
    def handle_s1f13_establish_communications(self) -> SecsMessageSimple:
        """處理 S1F13 並產生 S1F14"""
        # 建立通訊成功
        self.equipment_state = EquipmentState.HOST_OFFLINE
        self.control_state = ControlState.HOST_OFFLINE
        
        # S1F14: COMMACK=0 (接受), 設備資訊
        msg = SecsMessageSimple(1, 14)
        msg.add("L", [
            SecsItem("BINARY", b'\x00'),  # COMMACK = 0 (接受)
            SecsItem("L", [
                SecsItem("A", self.model),
                SecsItem("A", self.software_version)
            ])
        ])
        
        return msg
    
    def handle_s1f17_request_online(self) -> SecsMessageSimple:
        """處理 S1F17 並產生 S1F18"""
        # 設備上線
        self.equipment_state = EquipmentState.ONLINE_REMOTE
        self.control_state = ControlState.ONLINE_REMOTE
        
        # S1F18: ONLACK=0 (接受)
        msg = SecsMessageSimple(1, 18)
        msg.add("BINARY", b'\x00')  # ONLACK = 0
        
        return msg
    
    def handle_s2f13_equipment_constant_request(self, ecids: List[int]) -> SecsMessageSimple:
        """處理 S2F13 (設備常數請求) 並產生 S2F14"""
        # S2F14: 回傳設備常數值
        msg = SecsMessageSimple(2, 14)
        
        ec_values = []
        for ecid in ecids:
            if ecid == 1:
                ec_values.append(SecsItem("U4", 300))  # ECID 1: 溫度設定點
            elif ecid == 2:
                ec_values.append(SecsItem("U4", 120))  # ECID 2: 壓力設定點
            else:
                ec_values.append(SecsItem("L", []))    # 未知的 ECID
        
        msg.add("L", ec_values)
        return msg
    
    def handle_s2f31_date_time_request(self) -> SecsMessageSimple:
        """處理 S2F31 (時間請求) 並產生 S2F32"""
        # S2F32: 回傳當前時間
        msg = SecsMessageSimple(2, 32)
        current_time = time.strftime("%Y%m%d%H%M%S")
        msg.add("A", current_time)
        
        return msg
    
    def handle_s6f11_event_report(self, ceid: int) -> SecsMessageSimple:
        """處理 S6F11 (事件報告) 並產生 S6F12"""
        # S6F12: 回傳 ACKC6=0 (接受)
        msg = SecsMessageSimple(6, 12)
        msg.add("BINARY", b'\x00')  # ACKC6 = 0
        
        return msg
    
    def generate_s6f11_event_report(self, ceid: int, report_data: Dict) -> SecsMessageSimple:
        """產生 S6F11 事件報告"""
        msg = SecsMessageSimple(6, 11, wait=True)
        
        # CEID (Collection Event ID)
        msg.add("U4", ceid)
        
        # Report data
        reports = []
        for svid, value in report_data.items():
            if isinstance(value, str):
                reports.append(SecsItem("A", value))
            elif isinstance(value, float):
                reports.append(SecsItem("F4", value))
            elif isinstance(value, int):
                reports.append(SecsItem("U4", value))
        
        msg.add("L", reports)
        
        return msg
    
    def generate_s5f1_alarm_report(self, alarm_id: int, alarm_text: str) -> SecsMessageSimple:
        """產生 S5F1 鬧鈴報告"""
        msg = SecsMessageSimple(5, 1, wait=True)
        
        # ALCD (Alarm Code): 0x80 = Set alarm
        msg.add("BINARY", b'\x80')
        
        # ALID (Alarm ID)
        msg.add("U4", alarm_id)
        
        # ALTX (Alarm Text)
        msg.add("A", alarm_text)
        
        return msg


class HostController:
    """主機控制器模擬"""
    
    def __init__(self, name: str):
        self.name = name
    
    def send_s1f13_establish_communications(self) -> SecsMessageSimple:
        """發送 S1F13 建立通訊"""
        msg = SecsMessageSimple(1, 13, wait=True)
        msg.add("L", [])  # 空 LIST
        
        return msg
    
    def send_s1f17_request_online(self) -> SecsMessageSimple:
        """發送 S1F17 請求上線"""
        msg = SecsMessageSimple(1, 17, wait=True)
        msg.add("L", [])  # 空 LIST
        
        return msg
    
    def send_s2f13_ec_request(self, ecids: List[int]) -> SecsMessageSimple:
        """發送 S2F13 設備常數請求"""
        msg = SecsMessageSimple(2, 13, wait=True)
        
        # ECID List
        ecid_items = [SecsItem("U4", ecid) for ecid in ecids]
        msg.add("L", ecid_items)
        
        return msg
    
    def send_s2f31_date_time_request(self) -> SecsMessageSimple:
        """發送 S2F31 時間請求"""
        msg = SecsMessageSimple(2, 31, wait=True)
        msg.add("A", time.strftime("%Y%m%d%H%M%S"))
        
        return msg
    
    def send_s2f41_host_command(self, command: str, parameters: Dict) -> SecsMessageSimple:
        """發送 S2F41 主機命令"""
        msg = SecsMessageSimple(2, 41, wait=True)
        
        # RCMD (Remote Command)
        msg.add("A", command)
        
        # Parameters
        param_items = []
        for key, value in parameters.items():
            param_items.append(SecsItem("L", [
                SecsItem("A", key),
                SecsItem("A", str(value))
            ]))
        
        msg.add("L", param_items)
        
        return msg


def simulate_gem_communication():
    """模擬完整的 GEM 通訊流程"""
    
    print("=" * 70)
    print("GEM (Generic Equipment Model) 通訊流程模擬")
    print("=" * 70)
    print()
    
    # 建立設備和主機
    equipment = GemEquipment("EQP001", "Etcher-3000")
    host = HostController("MES-HOST")
    
    print(f"設備: {equipment.model} ({equipment.equipment_id})")
    print(f"主機: {host.name}")
    print(f"初始設備狀態: {equipment.equipment_state.name}")
    print()
    
    # === 階段 1: 建立通訊連線 ===
    print("=" * 70)
    print("階段 1: 建立通訊連線 (Establish Communications)")
    print("=" * 70)
    print()
    
    s1f13 = host.send_s1f13_establish_communications()
    print("主機 → 設備:")
    s1f13.display("  ")
    print()
    
    s1f14 = equipment.handle_s1f13_establish_communications()
    print("設備 → 主機:")
    s1f14.display("  ")
    print(f"  設備狀態變更: {equipment.equipment_state.name}")
    print()
    
    # === 階段 2: 設備上線 ===
    print("=" * 70)
    print("階段 2: 設備上線 (Request Online)")
    print("=" * 70)
    print()
    
    s1f17 = host.send_s1f17_request_online()
    print("主機 → 設備:")
    s1f17.display("  ")
    print()
    
    s1f18 = equipment.handle_s1f17_request_online()
    print("設備 → 主機:")
    s1f18.display("  ")
    print(f"  設備狀態變更: {equipment.equipment_state.name}")
    print(f"  控制狀態變更: {equipment.control_state.name}")
    print()
    
    # === 階段 3: 查詢設備常數 ===
    print("=" * 70)
    print("階段 3: 查詢設備常數 (Equipment Constant Request)")
    print("=" * 70)
    print()
    
    s2f13 = host.send_s2f13_ec_request([1, 2])
    print("主機 → 設備:")
    s2f13.display("  ")
    print()
    
    s2f14 = equipment.handle_s2f13_equipment_constant_request([1, 2])
    print("設備 → 主機:")
    s2f14.display("  ")
    print()
    
    # === 階段 4: 時間同步 ===
    print("=" * 70)
    print("階段 4: 時間同步 (Date and Time Request)")
    print("=" * 70)
    print()
    
    s2f31 = host.send_s2f31_date_time_request()
    print("主機 → 設備:")
    s2f31.display("  ")
    print()
    
    s2f32 = equipment.handle_s2f31_date_time_request()
    print("設備 → 主機:")
    s2f32.display("  ")
    print()
    
    # === 階段 5: 事件報告 ===
    print("=" * 70)
    print("階段 5: 事件報告 (Event Report)")
    print("=" * 70)
    print()
    
    # 模擬製程開始事件
    equipment.process_state = ProcessState.EXECUTING
    s6f11 = equipment.generate_s6f11_event_report(
        ceid=2001,
        report_data={
            1: "EXECUTING",
            2: 25.5,
            3: 100,
            4: 1
        }
    )
    
    print("設備 → 主機 (自發性事件):")
    s6f11.display("  ")
    print()
    
    s6f12 = equipment.handle_s6f11_event_report(2001)
    print("主機 → 設備:")
    s6f12.display("  ")
    print()
    
    # === 階段 6: 鬧鈴報告 ===
    print("=" * 70)
    print("階段 6: 鬧鈴報告 (Alarm Report)")
    print("=" * 70)
    print()
    
    s5f1 = equipment.generate_s5f1_alarm_report(
        alarm_id=3001,
        alarm_text="Temperature exceeds limit"
    )
    
    print("設備 → 主機 (鬧鈴觸發):")
    s5f1.display("  ")
    print()
    
    # === 階段 7: 遠端命令 ===
    print("=" * 70)
    print("階段 7: 遠端命令 (Host Command)")
    print("=" * 70)
    print()
    
    s2f41 = host.send_s2f41_host_command(
        command="START",
        parameters={"RECIPE_ID": "RCP001", "LOT_ID": "LOT12345"}
    )
    
    print("主機 → 設備:")
    s2f41.display("  ")
    print()
    
    # === 總結 ===
    print("=" * 70)
    print("GEM 通訊協定重點")
    print("=" * 70)
    print("""
1. GEM 狀態模型
   - Equipment State: OFFLINE, HOST_OFFLINE, ONLINE_LOCAL, ONLINE_REMOTE
   - Control State: 控制權限狀態
   - Process State: 製程執行狀態

2. 常見 SECS Stream
   - Stream 1: 設備狀態與控制
   - Stream 2: 設備控制與資料
   - Stream 5: 鬧鈴管理
   - Stream 6: 資料收集與事件報告
   - Stream 7: 製程程式管理
   - Stream 10: 終端服務

3. 通訊流程
   ① 建立通訊 (S1F13/F14)
   ② 設備上線 (S1F17/F18)
   ③ 狀態查詢 (S1F1/F2)
   ④ 資料收集 (S6F11/F12)
   ⑤ 遠端控制 (S2F41/F42)

4. 事件與鬧鈴
   - CEID (Collection Event ID): 事件識別碼
   - ALID (Alarm ID): 鬧鈴識別碼
   - SVID (Status Variable ID): 狀態變數識別碼
   - ECID (Equipment Constant ID): 設備常數識別碼

5. 實務應用
   - 即時監控設備狀態
   - 自動化製程控制
   - 異常事件追蹤
   - 生產履歷記錄
    """)
    
    print("\n" + "=" * 70)
    print("推薦的 Python SECS/GEM 套件")
    print("=" * 70)
    print("""
1. secsgem (https://github.com/bparzella/secsgem)
   - 完整的 SECS/GEM 實作
   - 支援 HSMS 和 SECS-I
   - 提供 GEM 狀態機

2. secs4net (C# 套件，可用 pythonnet 呼叫)
   - 高效能 HSMS 實作
   - 適合工業應用

安裝指令:
  pip install secsgem
    """)


if __name__ == "__main__":
    simulate_gem_communication()