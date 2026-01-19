# S1F16 OFLACK 解析修正報告

## 問題描述

在 `aim_secs_test.py` 的 S1F15/S1F16 測試中，S1F16 回應無法正確解析 OFLACK 值，顯示錯誤訊息：

```
✓ 收到 S1F16 回應
  無法解析 OFLACK: b'!\x01\x00'
```

## 問題原因

1. **`response.data` 的類型**: `response.data` 是原始 `bytes` 類型，而非 secsgem 的 OFLACK 物件
2. **SECS-II 編碼格式**: `b'!\x01\x00'` 是 SECS-II 標準編碼格式：
   - `0x21` (byte 0): 格式字節 (BINARY 格式, 1-byte length)
   - `0x01` (byte 1): 長度 = 1 byte
   - `0x00` (byte 2): OFLACK 值 = 0 (接受)

3. **原有程式碼假設**: 假設 `response.data` 是 OFLACK 物件並有 `value` 屬性，但實際上當 secsgem 未自動解碼時，返回的是原始 bytes

## 修正方案

在 `test_s1f15_request_offline()` 方法中新增多層解析邏輯：

### 1. 原始 Bytes 解析 (場景 1)

```python
if isinstance(oflack_data, bytes):
    # SECS-II BINARY 格式編碼
    if len(oflack_data) >= 3:
        format_byte = oflack_data[0]
        # 檢查格式是否為 BINARY
        if (format_byte >> 2) & 0x3F == 0:
            length_indicator = format_byte & 0x03
            if length_indicator == 1 and len(oflack_data) >= 3:
                oflack = oflack_data[2]  # 取值
```

### 2. OFLACK 物件解析 (場景 2)

```python
elif hasattr(oflack_data, 'value'):
    value_bytes = oflack_data.value
    oflack = value_bytes[0] if len(value_bytes) > 0 else 0
```

### 3. 備用解析 (場景 3)

```python
else:
    # 字串解析備用方案
    import re
    data_str = str(oflack_data)
    match = re.search(r'<B (0x[0-9A-Fa-f]+)>', data_str)
    if match:
        hex_value = match.group(1)
        oflack = int(hex_value, 16)
```

## 修正結果

修正後，S1F16 測試成功解析 OFLACK：

```
----------------------------------------------------------------------
測試 S1F15/S1F16 (Request OFF-LINE)
----------------------------------------------------------------------
發送 S1F15 (Request OFF-LINE)...
✓ 收到 S1F16 回應
  OFLACK: 0 (接受) [直接取值]
```

## 修正位置

檔案: `aim_secs_test.py`
方法: `test_s1f15_request_offline()` 
行數: 459-576

## 技術細節

### SECS-II BINARY 編碼格式

| Byte | 值 | 說明 |
|------|-----|------|
| 0 | 0x21 | Format byte (0010 0001) <br> - Bits 2-7: Format code (0 = BINARY) <br> - Bits 0-1: Length indicator (1 = 1 byte) |
| 1 | 0x01 | Data length (1 byte) |
| 2 | 0x00 | OFLACK value (0 = ACK, accepted) |

### OFLACK 值定義

- **0**: 接受 (ACK, accepted)
- **1-255**: 拒絕 (NACK, rejected)

## 相關檔案

- `aim_secs_test.py:435-576` - S1F15/S1F16 測試方法
- `logs/20260119135514_s7.log:49` - 原始失敗 log
- `logs/20260119140502_s1.log` - 修正後成功 log

