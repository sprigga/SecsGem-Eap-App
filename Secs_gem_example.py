"""
SECS/GEM 通訊協定範例程式
展示基本的 SECS-II 訊息格式和 S1F1/S1F2 通訊流程
"""

import struct
import socket
from enum import Enum
from typing import List, Union

class SecsDataType(Enum):
    """SECS-II 資料型態"""
    LIST = 0x00      # List (項目清單)
    BINARY = 0x08    # Binary (二進位資料)
    BOOLEAN = 0x09   # Boolean (布林值)
    ASCII = 0x10     # ASCII 字串
    I8 = 0x18        # 8-byte 整數
    I4 = 0x30        # 4-byte 整數
    I2 = 0x28        # 2-byte 整數
    I1 = 0x24        # 1-byte 整數
    F8 = 0x40        # 8-byte 浮點數
    F4 = 0x44        # 4-byte 浮點數
    U8 = 0x50        # 8-byte 無符號整數
    U4 = 0x58        # 4-byte 無符號整數
    U2 = 0x54        # 2-byte 無符號整數
    U1 = 0x4C        # 1-byte 無符號整數


class SecsMessage:
    """SECS-II 訊息類別"""
    
    def __init__(self, stream: int, function: int, w_bit: bool = False, 
                 device_id: int = 0, system_bytes: int = 0):
        self.stream = stream          # Stream 編號
        self.function = function      # Function 編號
        self.w_bit = w_bit           # Wait bit (是否需要回覆)
        self.device_id = device_id   # 設備 ID
        self.system_bytes = system_bytes  # 系統位元組 (訊息追蹤用)
        self.data = []               # 訊息資料內容
    
    def add_item(self, data_type: SecsDataType, value):
        """新增資料項目"""
        self.data.append((data_type, value))
    
    def encode(self) -> bytes:
        """編碼成 SECS-II 二進位格式"""
        # 編碼訊息內容
        message_data = self._encode_items(self.data)
        
        # 建立訊息標頭 (10 bytes)
        header = bytearray(10)
        
        # Bytes 0-1: Session ID (在 HSMS 中使用)
        header[0:2] = struct.pack('>H', self.device_id)
        
        # Byte 2: Header Byte 2 (0x00)
        header[2] = 0x00
        
        # Byte 3: PType (0x00 for SECS-II)
        header[3] = 0x00
        
        # Byte 4: SType (0x00 for Data Message)
        header[4] = 0x00
        
        # Byte 5: System Bytes[0]
        header[5] = (self.system_bytes >> 24) & 0xFF
        
        # Bytes 6-9: System Bytes[1-3]
        header[6:10] = struct.pack('>I', self.system_bytes & 0xFFFFFF)
        
        # 重新計算標頭第一部分 (包含長度)
        message_length = len(message_data) + 10
        
        # HSMS Message Header (4 bytes length + 10 bytes header)
        full_header = struct.pack('>I', message_length) + header
        
        # 在標頭中編碼 Stream 和 Function
        stream_byte = self.stream & 0x7F
        if self.w_bit:
            stream_byte |= 0x80
        
        # 建立 SECS-II 標頭 (替代原本的部分)
        secs_header = bytes([stream_byte, self.function])
        
        return full_header + secs_header + message_data
    
    def _encode_items(self, items: List) -> bytes:
        """編碼資料項目"""
        if not items:
            return b''
        
        result = bytearray()
        
        for data_type, value in items:
            if data_type == SecsDataType.ASCII:
                # ASCII 字串編碼
                encoded_value = value.encode('ascii')
                length = len(encoded_value)
                
                # Format byte + length
                if length <= 255:
                    result.extend([data_type.value | 0x01, length])
                else:
                    result.extend([data_type.value | 0x02, 
                                  (length >> 8) & 0xFF, length & 0xFF])
                
                result.extend(encoded_value)
            
            elif data_type == SecsDataType.LIST:
                # LIST 型態
                list_items = value if isinstance(value, list) else []
                result.extend([data_type.value | 0x01, len(list_items)])
                result.extend(self._encode_items(list_items))
            
            elif data_type == SecsDataType.U1:
                # 1-byte 無符號整數
                result.extend([data_type.value | 0x01, 0x01])
                result.append(value & 0xFF)
            
            elif data_type == SecsDataType.U2:
                # 2-byte 無符號整數
                result.extend([data_type.value | 0x01, 0x02])
                result.extend(struct.pack('>H', value))
            
            elif data_type == SecsDataType.U4:
                # 4-byte 無符號整數
                result.extend([data_type.value | 0x01, 0x04])
                result.extend(struct.pack('>I', value))
        
        return bytes(result)
    
    @classmethod
    def decode(cls, data: bytes):
        """解碼 SECS-II 訊息"""
        if len(data) < 14:
            raise ValueError("訊息太短，無法解析")
        
        # 解析 HSMS 標頭
        message_length = struct.unpack('>I', data[0:4])[0]
        device_id = struct.unpack('>H', data[4:6])[0]
        system_bytes = struct.unpack('>I', data[6:10])[0]
        
        # 解析 SECS-II 標頭
        stream_byte = data[14]
        w_bit = bool(stream_byte & 0x80)
        stream = stream_byte & 0x7F
        function = data[15]
        
        message = cls(stream, function, w_bit, device_id, system_bytes)
        
        # 解析資料內容
        if len(data) > 16:
            message.data = cls._decode_items(data[16:])
        
        return message
    
    @classmethod
    def _decode_items(cls, data: bytes) -> List:
        """解碼資料項目"""
        items = []
        offset = 0
        
        while offset < len(data):
            format_byte = data[offset]
            data_type_code = format_byte & 0xFC
            length_bytes = format_byte & 0x03
            
            offset += 1
            
            # 讀取長度
            if length_bytes == 1:
                length = data[offset]
                offset += 1
            elif length_bytes == 2:
                length = struct.unpack('>H', data[offset:offset+2])[0]
                offset += 2
            elif length_bytes == 3:
                length = struct.unpack('>I', b'\x00' + data[offset:offset+3])[0]
                offset += 3
            else:
                length = 0
            
            # 根據資料型態解析
            if data_type_code == SecsDataType.ASCII.value:
                value = data[offset:offset+length].decode('ascii')
                items.append((SecsDataType.ASCII, value))
            elif data_type_code == SecsDataType.LIST.value:
                # 遞迴解析 LIST
                list_data = data[offset:offset+length]
                value = cls._decode_items(list_data)
                items.append((SecsDataType.LIST, value))
            elif data_type_code == SecsDataType.U1.value:
                value = data[offset]
                items.append((SecsDataType.U1, value))
            elif data_type_code == SecsDataType.U2.value:
                value = struct.unpack('>H', data[offset:offset+2])[0]
                items.append((SecsDataType.U2, value))
            elif data_type_code == SecsDataType.U4.value:
                value = struct.unpack('>I', data[offset:offset+4])[0]
                items.append((SecsDataType.U4, value))
            
            offset += length
        
        return items
    
    def __str__(self):
        w = "W" if self.w_bit else ""
        return f"S{self.stream}F{self.function}{w} SystemBytes={self.system_bytes}"


class SecsEquipment:
    """模擬 SECS 設備"""
    
    def __init__(self, device_id: int = 0, mdln: str = "SIMULATOR", 
                 softrev: str = "1.0.0"):
        self.device_id = device_id
        self.mdln = mdln          # 設備型號
        self.softrev = softrev    # 軟體版本
        self.system_counter = 0
    
    def get_next_system_bytes(self) -> int:
        """取得下一個系統位元組計數"""
        self.system_counter += 1
        return self.system_counter
    
    def create_s1f1(self) -> SecsMessage:
        """建立 S1F1 (Are You There Request)"""
        msg = SecsMessage(
            stream=1, 
            function=1, 
            w_bit=True,
            device_id=self.device_id,
            system_bytes=self.get_next_system_bytes()
        )
        return msg
    
    def create_s1f2(self, request_msg: SecsMessage) -> SecsMessage:
        """建立 S1F2 (Are You There Data)"""
        msg = SecsMessage(
            stream=1,
            function=2,
            w_bit=False,
            device_id=self.device_id,
            system_bytes=request_msg.system_bytes
        )
        
        # S1F2 資料格式: LIST 2 (MDLN, SOFTREV)
        msg.add_item(SecsDataType.LIST, [
            (SecsDataType.ASCII, self.mdln),
            (SecsDataType.ASCII, self.softrev)
        ])
        
        return msg
    
    def create_s1f13(self) -> SecsMessage:
        """建立 S1F13 (Establish Communications Request)"""
        msg = SecsMessage(
            stream=1,
            function=13,
            w_bit=True,
            device_id=self.device_id,
            system_bytes=self.get_next_system_bytes()
        )
        
        # S1F13 資料格式: LIST 0 (空的)
        msg.add_item(SecsDataType.LIST, [])
        
        return msg
    
    def create_s1f14(self, request_msg: SecsMessage, 
                     commack: int = 0) -> SecsMessage:
        """建立 S1F14 (Establish Communications Acknowledge)"""
        msg = SecsMessage(
            stream=1,
            function=14,
            w_bit=False,
            device_id=self.device_id,
            system_bytes=request_msg.system_bytes
        )
        
        # S1F14 資料格式: LIST 2 (COMMACK, DATA)
        msg.add_item(SecsDataType.LIST, [
            (SecsDataType.BINARY, bytes([commack])),  # 0=成功
            (SecsDataType.LIST, [
                (SecsDataType.ASCII, self.mdln),
                (SecsDataType.ASCII, self.softrev)
            ])
        ])
        
        return msg


def demonstrate_secs_communication():
    """展示 SECS 通訊流程"""
    
    print("=" * 60)
    print("SECS/GEM 通訊協定展示")
    print("=" * 60)
    print()
    
    # 建立設備實例
    equipment = SecsEquipment(
        device_id=1,
        mdln="TEL-Mark8",
        softrev="2.3.1"
    )
    
    host = SecsEquipment(
        device_id=0,
        mdln="HOST-MES",
        softrev="3.0.0"
    )
    
    # === 場景 1: S1F1/S1F2 (Are You There) ===
    print("場景 1: 主機詢問設備是否在線 (S1F1/S1F2)")
    print("-" * 60)
    
    # 主機發送 S1F1
    s1f1 = host.create_s1f1()
    print(f"\n主機 → 設備: {s1f1}")
    print("訊息內容: (空訊息)")
    
    s1f1_bytes = s1f1.encode()
    print(f"編碼後長度: {len(s1f1_bytes)} bytes")
    print(f"十六進位: {s1f1_bytes.hex()}")
    
    # 設備回覆 S1F2
    s1f2 = equipment.create_s1f2(s1f1)
    print(f"\n設備 → 主機: {s1f2}")
    print(f"訊息內容:")
    print(f"  - 設備型號 (MDLN): {equipment.mdln}")
    print(f"  - 軟體版本 (SOFTREV): {equipment.softrev}")
    
    s1f2_bytes = s1f2.encode()
    print(f"編碼後長度: {len(s1f2_bytes)} bytes")
    print(f"十六進位: {s1f2_bytes.hex()}")
    
    # === 場景 2: S1F13/S1F14 (Establish Communications) ===
    print("\n" + "=" * 60)
    print("場景 2: 建立通訊連線 (S1F13/S1F14)")
    print("-" * 60)
    
    # 主機發送 S1F13
    s1f13 = host.create_s1f13()
    print(f"\n主機 → 設備: {s1f13}")
    print("訊息內容: LIST 0 (建立通訊請求)")
    
    s1f13_bytes = s1f13.encode()
    print(f"編碼後長度: {len(s1f13_bytes)} bytes")
    print(f"十六進位: {s1f13_bytes.hex()}")
    
    # 設備回覆 S1F14
    s1f14 = equipment.create_s1f14(s1f13, commack=0)
    print(f"\n設備 → 主機: {s1f14}")
    print(f"訊息內容:")
    print(f"  - 通訊確認碼 (COMMACK): 0 (接受)")
    print(f"  - 設備型號: {equipment.mdln}")
    print(f"  - 軟體版本: {equipment.softrev}")
    
    s1f14_bytes = s1f14.encode()
    print(f"編碼後長度: {len(s1f14_bytes)} bytes")
    print(f"十六進位: {s1f14_bytes.hex()}")
    
    # === 展示訊息解碼 ===
    print("\n" + "=" * 60)
    print("展示訊息解碼功能")
    print("-" * 60)
    
    # 解碼 S1F2
    decoded_s1f2 = SecsMessage.decode(s1f2_bytes)
    print(f"\n解碼 S1F2: {decoded_s1f2}")
    print(f"資料內容: {decoded_s1f2.data}")
    
    print("\n" + "=" * 60)
    print("SECS 通訊協定重點說明")
    print("=" * 60)
    print("""
1. Stream 和 Function 編號
   - Stream: 訊息類別 (1-127)
   - Function: 特定功能 (1-255)
   - 偶數 Function 通常是回覆訊息

2. W-bit (Wait bit)
   - 設定為 1 表示需要回覆
   - 設定為 0 表示不需要回覆

3. System Bytes
   - 用於追蹤請求和回覆的配對
   - 回覆訊息必須使用相同的 System Bytes

4. 常見的 Stream 1 訊息
   - S1F1/F2: Are You There (設備狀態查詢)
   - S1F13/F14: Establish Communications (建立通訊)
   - S1F15/F16: Request Offline (離線請求)
   - S1F17/F18: Request Online (上線請求)

5. 資料型態
   - LIST: 項目清單
   - ASCII: 文字字串
   - BINARY: 二進位資料
   - U1/U2/U4: 無符號整數
   - I1/I2/I4: 有符號整數
   - F4/F8: 浮點數
    """)


if __name__ == "__main__":
    demonstrate_secs_communication()