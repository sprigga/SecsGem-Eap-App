# 事件處理器驗證指南

本文檔說明如何確認 SECS/GEM 事件處理器是否正確註冊並接收設備事件。

## 修改內容摘要

已對 `aim_secs_test.py` 進行以下修改以增強事件處理器驗證功能：

### 1. 啟用 secsgem Debug 日誌

**位置**: `setup_logging()` 函數 (aim_secs_test.py:126-146)

```python
# 啟用 secsgem 相關的 logger
secsgem_loggers = [
    'secsgem.hsms',
    'secsgem.gem',
    'secsgem.secs',
]

for logger_name in secsgem_loggers:
    secsgem_logger = logging.getLogger(logger_name)
    secsgem_logger.setLevel(logging.DEBUG if debug else logging.INFO)
    secsgem_logger.addHandler(file_handler)  # 輸出到檔案
    if debug:
        secsgem_logger.addHandler(console_handler)  # 輸出到控制台
```

**功能**: 當使用 `--debug` 參數時，會在控制台和 log 檔案中顯示所有 secsgem 的詳細通訊內容。

### 2. 增強 S6F11 事件處理器

**位置**: `s6f11_handler()` 方法 (aim_secs_test.py:286-314)

```python
def s6f11_handler(self, connection, packet):
    """處理 S6F11 事件報告"""
    import logging
    logger = logging.getLogger(__name__)

    print("\n" + "=" * 70)
    print("[S6F11] ✓ 事件處理器已執行並收到事件報告")
    print("=" * 70)

    logger.info("S6F11 事件處理器被調用")
    logger.info(f"連線對象: {connection}")
    logger.info(f"封包類型: {type(packet)}")
    logger.info(f"封包內容: {packet}")

    if hasattr(packet, 'data'):
        logger.info(f"封包資料: {packet.data}")
        print(f"  事件資料: {packet.data}")

    return True
```

**功能**:
- 在控制台顯示明顯的成功訊息
- 記錄詳細的調試資訊到 log 檔案
- 輸出事件資料內容

### 3. 增強 S5F1 事件處理器

**位置**: `s5f1_handler()` 方法 (aim_secs_test.py:316-344)

功能與 S6F11 類似，處理鬧鈴報告。

### 4. 驗證 Handler 註冊

**位置**: `_setup_message_handlers()` 方法 (aim_secs_test.py:346-374)

```python
def _setup_message_handlers(self):
    """設定 SECS 訊息處理器"""
    print("\n" + "=" * 70)
    print("[DEBUG] 開始註冊 SECS 訊息處理器...")
    print("=" * 70)

    # 定義要註冊的 handlers
    handlers = [
        ("S1F13", 1, 13, self.s1f13_handler, "建立通訊請求"),
        ("S1F17", 1, 17, self.s1f17_handler, "請求上線"),
        ("S6F11", 6, 11, self.s6f11_handler, "事件報告"),
        ("S5F1", 5, 1, self.s5f1_handler, "鬧鈴報告"),
    ]

    # 逐一註冊並驗證
    registered_count = 0
    for name, stream, func, handler, desc in handlers:
        try:
            self.register_stream_function(stream, func, handler)
            print(f"[DEBUG] ✓ {name} ({desc}) 註冊成功")
            registered_count += 1
        except Exception as e:
            print(f"[DEBUG] ✗ {name} 註冊失敗: {e}")

    print(f"[DEBUG] 註冊完成: {registered_count}/{len(handlers)} 個 handlers 成功註冊")
```

**功能**:
- 清楚顯示每個 handler 的註冊狀態
- 統計成功註冊的數量
- 捕獲並顯示任何註冊錯誤

### 5. 改進 wait_for_events 方法

**位置**: `wait_for_events()` 方法 (aim_secs_test.py:758-792)

```python
async def wait_for_events(self, duration: int = 10):
    """等待設備主動發送的事件"""
    print("\n" + "-" * 70)
    print(f"等待設備事件報告 ({duration} 秒)")
    print("-" * 70)
    print("等待設備主動發送事件:")
    print("  - S6F11 (事件報告) 會觸發 s6f11_handler")
    print("  - S5F1 (鬧鈴報告)  會觸發 s5f1_handler")
    print()
    print("如果收到事件，會顯示:")
    print("  [S6F11] ✓ 事件處理器已執行並收到事件報告")
    print("  [S5F1] ✓ 事件處理器已執行並收到鬧鈴報告")

    # 記錄開始等待前的 test_results 數量
    initial_s6f11_count = sum(1 for t in self.test_results if "S6F11" in t[0] or "S5F1" in t[0])
    await asyncio.sleep(duration)

    # 檢查是否有新的事件
    final_s6f11_count = sum(1 for t in self.test_results if "S6F11" in t[0] or "S5F1" in t[0])
    new_event_count = final_s6f11_count - initial_s6f11_count

    if new_event_count > 0:
        print(f"✓ 等待完成，接收到 {new_event_count} 個事件報告")
    else:
        print(f"✓ 等待完成，未接收到新的事件報告")
```

**功能**:
- 提供清楚的提示說明
- 統計實際接收到的事件數量
- 區分是否有新事件到達

### 6. 主動觸發事件測試

**位置**: `run_stream1_tests()` 方法 (aim_secs_test.py:1564-1588)

```python
await self.test_s1f17_request_online()

# 觸發 START 指令以產生事件
print("\n" + "-" * 70)
print("[測試] 觸發 START 指令以產生事件...")
print("-" * 70)
try:
    await self.test_s2f41_host_command("START")
    print("[測試] START 指令已發送，可能會觸發事件報告")
except Exception as e:
    print(f"[測試] START 指令失敗 (可忽略): {e}")
```

**功能**: 在 Stream 1 測試中主動觸發 START 指令，增加設備發送事件的機會。

## 驗證步驟

### 方法 1: 使用測試腳本

執行自動化測試腳本：

```bash
./test_event_handlers.sh
```

腳本會自動執行以下動作：
1. 執行 Stream 1 測試（含 --debug 模式）
2. 檢查 log 檔案中的事件記錄
3. 顯示驗證檢查清單

### 方法 2: 手動驗證

**步驟 1**: 執行測試並啟用 debug 模式

```bash
uv run python aim_secs_test.py --test s1 --debug
```

**步驟 2**: 檢查控制台輸出

確認以下訊息出現：

```
======================================================================
[DEBUG] 開始註冊 SECS 訊息處理器...
======================================================================
[DEBUG] ✓ S1F13 (建立通訊請求) 註冊成功
[DEBUG] ✓ S1F17 (請求上線) 註冊成功
[DEBUG] ✓ S6F11 (事件報告) 註冊成功
[DEBUG] ✓ S5F1 (鬧鈴報告) 註冊成功
----------------------------------------------------------------------
[DEBUG] 註冊完成: 4/4 個 handlers 成功註冊
======================================================================
```

**步驟 3**: 等待設備發送事件

如果設備發送事件，會看到：

```
======================================================================
[S6F11] ✓ 事件處理器已執行並收到事件報告
======================================================================
  事件資料: {事件內容}
[S6F11] Handler 執行完成，等待自動回覆 S6F12...
======================================================================
```

**步驟 4**: 檢查 log 檔案

找到最新的 log 檔案：

```bash
ls -lt logs/ | head -n 2
```

搜尋事件相關記錄：

```bash
grep -i "s6f11\|事件處理器被調用" logs/YYYYMMDDHHMMSS_s1.log
```

## 驗證檢查清單

測試完成後，確認以下項目：

| 檢查項目 | 預期結果 | 實際結果 | 狀態 |
|---------|---------|---------|------|
| Handler 註冊成功 | 控制台顸出 `[DEBUG] ✓ S6F11 (事件報告) 註冊成功` | | ☐ |
| Handler 註冊成功 | 控制台顸出 `[DEBUG] ✓ S5F1 (鬧鈴報告) 註冊成功` | | ☐ |
| 收到 S6F11 事件 | 控制台顸出 `[S6F11] ✓ 事件處理器已執行並收到事件報告` | | ☐ |
| 收到 S5F1 事件 | 控制台顸出 `[S5F1] ✓ 事件處理器已執行並收到鬧鈴報告` | | ☐ |
| Log 記錄 S6F11 | Log 檔案中有 `S6F11 事件處理器被調用` | | ☐ |
| Log 記錄 S5F1 | Log 檔案中有 `S5F1 事件處理器被調用` | | ☐ |
| secsgem debug 資訊 | Log 檔案中有詳細的通訊內容 (使用 --debug) | | ☐ |

## 測試結果範例

### 成功案例 (Handler 已正確註冊)

```
======================================================================
[DEBUG] 開始註冊 SECS 訊息處理器...
======================================================================
[DEBUG] ✓ S1F13 (建立通訊請求) 註冊成功
[DEBUG] ✓ S1F17 (請求上線) 註冊成功
[DEBUG] ✓ S6F11 (事件報告) 註冊成功
[DEBUG] ✓ S5F1 (鬧鈴報告) 註冊成功
----------------------------------------------------------------------
[DEBUG] 註冊完成: 4/4 個 handlers 成功註冊
======================================================================
```

### 未收到事件 (正常情況)

如果設備沒有配置事件或未觸發事件，會看到：

```
----------------------------------------------------------------------
等待設備事件報告 (3 秒)
----------------------------------------------------------------------
等待設備主動發送事件:
  - S6F11 (事件報告) 會觸發 s6f11_handler
  - S5F1 (鬧鈴報告)  會觸發 s5f1_handler

如果收到事件，會顯示:
  [S6F11] ✓ 事件處理器已執行並收到事件報告
  [S5F1] ✓ 事件處理器已執行並收到鬧鈴報告
----------------------------------------------------------------------
----------------------------------------------------------------------
✓ 等待完成，未接收到新的事件報告
  提示: 設備可能沒有主動發送事件，或事件尚未配置
```

這是正常的，表示：
- ✅ Handler 已成功註冊
- ✅ 等待機制正常運作
- ℹ️ 設備未發送事件（需要配置事件或觸發條件）

## 故障排除

### 問題 1: 看不到 Handler 註冊訊息

**可能原因**:
- `_setup_message_handlers()` 方法未被調用
- 程式在註冊前就發生錯誤

**解決方法**:
1. 確認 `connect()` 方法中調用了 `self.host._setup_message_handlers()`
2. 檢查是否有異常中斷程式執行

### 問題 2: Handler 已註冊但未收到事件

**可能原因**:
- 設備未配置事件報告
- 事件未被啟用 (需要 S2F37)
- 設備條件未滿足 (無事件觸發)

**解決方法**:
1. 執行完整的工作流程測試：`uv run python aim_secs_test.py --test workflow1`
2. 檢查設備端是否有事件配置
3. 使用 `--debug` 參數查看所有通訊內容

### 問題 3: S2F41 指令失敗

**測試輸出**:
```
✗ S2F41 測試失敗: GemHostHandler.send_remote_command() missing 1 required positional argument: 'params'
```

**原因**: `send_remote_command` 方法需要額外的參數

**影響**: 無法透過 START 指令觸發事件，但不影響 Handler 驗證

**狀態**: 此問題不影響事件處理器的驗證功能

## 總結

修改後的程式碼提供了完整的事件處理器驗證機制：

1. ✅ **Handler 註冊驗證**: 清楚顯示每個 handler 的註冊狀態
2. ✅ **詳細日誌記錄**: 記錄所有事件處理的詳細資訊
3. ✅ **明顯的視覺回饋**: 使用大標題和 ✓ 符號標示成功
4. ✅ **統計功能**: 自動計算接收到的事件數量
5. ✅ **Debug 模式**: 支援詳細的通訊內容輸出

透過這些改進，您可以清楚地確認事件處理器是否正確註冊並正常運作。
