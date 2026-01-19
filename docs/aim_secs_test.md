# AIM CECS SECS/GEM 連線測試程式

## 概述

`aim_secs_test.py` 是一個使用 `secsgem` 套件連線到 AIM CECS 設備進行 SECS/GEM 通訊測試的 Python 程式。程式實作了主機端 (Host) 的功能，主動連線到被動模式的設備。

**更新日期**: 2026-01-19
**版本**: 2.0 (根據 aim_default_smd.txt 擴充測試範圍)

## 依賴套件

```bash
pip install secsgem
# 或使用 uv
uv pip install secsgem
```

## 執行方式

```bash
# 執行所有測試
uv run python aim_secs_test.py

# 執行基礎測試 (僅 Stream 1)
uv run python aim_secs_test.py --test basic

# 執行特定 Stream 測試
uv run python aim_secs_test.py --test s1  # 通訊與狀態管理
uv run python aim_secs_test.py --test s2  # 設備控制
uv run python aim_secs_test.py --test s5  # 警報管理
uv run python aim_secs_test.py --test s6  # 事件報告
uv run python aim_secs_test.py --test s7  # 配方管理

# 啟用除錯模式
uv run python aim_secs_test.py --debug
```

## 支援的 SECS/GEM 訊息

### Stream 1 - 通訊與狀態管理

| 訊息 | 功能 | 測試方法 |
|------|------|----------|
| S1F1/S1F2 | Are You There | `test_s1f1_are_you_there()` |
| S1F3/S1F4 | Equipment Status Request | `test_s1f3_equipment_status()` |
| S1F11/S1F12 | Status Variable Namelist | `test_s1f11_status_variable_namelist()` |
| S1F13/S1F14 | Establish Communications | `test_s1f13_establish_communications()` |
| S1F17/S1F18 | Request ON-LINE | `test_s1f17_request_online()` |

### Stream 2 - 設備控制

| 訊息 | 功能 | 測試方法 |
|------|------|----------|
| S2F13/S2F14 | Equipment Constant Request | `test_s2f13_equipment_constant_request()` |
| S2F15/S2F16 | New Equipment Constant Send | `test_s2f15_new_equipment_constant()` |
| S2F17/S2F18 | Date and Time Request | 內建於 secsgem |
| S2F29/S2F30 | ECID Namelist | `test_s2f29_ecid_namelist()` |
| S2F31/S2F32 | Date and Time Set | 內建於 secsgem |
| S2F33/S2F34 | Define Report | 內建於 secsgem |
| S2F35/S2F36 | Link Event Report | 內建於 secsgem |
| S2F37/S2F38 | Enable/Disable Event | 內建於 secsgem |
| S2F41/S2F42 | Host Command Send | `test_s2f41_host_command()` |

### Stream 5 - 警報管理

| 訊息 | 功能 | 測試方法 |
|------|------|----------|
| S5F1/S5F2 | Alarm Report Send (被動接收) | `s5f1_handler()` |
| S5F3/S5F4 | Enable/Disable Alarm | 內建於 secsgem |
| S5F5/S5F6 | List Alarms | `test_s5f5_list_alarms()` |
| S5F7/S5F8 | List Enabled Alarms | `test_s5f7_list_enabled_alarms()` |

### Stream 6 - 事件報告

| 訊息 | 功能 | 測試方法 |
|------|------|----------|
| S6F11/S6F12 | Event Report Send (被動接收) | `s6f11_handler()` |
| S6F15/S6F16 | Event Report Request | `test_s6f15_event_report_request()` |
| S6F19/S6F20 | Individual Report | 內建於 secsgem |

### Stream 7 - 配方管理

| 訊息 | 功能 | 測試方法 |
|------|------|----------|
| S7F1/S7F2 | PP Load Inquire | 內建於 secsgem |
| S7F3/S7F4 | Process Program Send | 內建於 secsgem |
| S7F5/S7F6 | PP Request | 內建於 secsgem |
| S7F17/S7F18 | Delete Process Program | 內建於 secsgem |
| S7F19/S7F20 | PP Directory | `test_s7f19_pp_directory()` |

## 程式架構

### 設定參數 (AIM_CONFIG)

| 參數 | 說明 | 預設值 |
|------|------|--------|
| `host` | AIM CECS 設備 IP 位址 | `192.168.30.17` |
| `port` | HSMS 連接埠 | `5000` |
| `device_id` | 主機端 Device ID (session_id) | `0x01` |
| `connect_mode` | 連線模式 (ACTIVE/PASSIVE) | `ACTIVE` |
| `t3` | 回覆超時時間 (秒) | `45.0` |
| `connect_timeout` | 連線等待超時 (秒) | `30` |
| `host_mdl` | 主機識別名稱 | `AIM-TEST-HOST` |
| `host_softrev` | 主機軟體版本 | `1.0.0` |
| `test_svids` | 測試用 SVID 列表 | `[0, 1, 2, 10, 100, 1000]` |
| `test_ecids` | 測試用 ECID 列表 | `[0, 1, 2, 10, 100]` |
| `test_ceids` | 測試用 CEID 列表 | `[1000, 1001, 1002]` |
| `test_rptids` | 測試用 RPTID 列表 | `[100, 101]` |
| `test_dataid` | 測試用 DATAID | `1` |
| `test_remote_commands` | 測試用遠端指令 | `["START", "STOP", "ABORT", "PAUSE"]` |

### 類別結構

```
aim_secs_test.py
├── AIM_CONFIG (設定參數)
│
├── AimGemHost (GEM 主機處理器)
│   ├── __init__() - 初始化
│   ├── _on_connected() - 連線建立事件
│   ├── _on_disconnected() - 連線中斷事件
│   ├── _on_state_changed() - 狀態變更事件
│   ├── on_connection_established() - 通訊建立完成
│   ├── s1f13_handler() - S1F13 訊息處理
│   ├── s1f17_handler() - S1F17 訊息處理
│   ├── s6f11_handler() - S6F11 事件報告處理
│   ├── s5f1_handler() - S5F1 鬧鈴報告處理
│   └── _setup_message_handlers() - 設定訊息處理器
│
└── AimSecsTest (測試案例類別)
    ├── setup() - 建立 HSMS 連線設定
    ├── connect() - 建立連線
    │
    ├── Stream 1 測試方法
    │   ├── test_s1f1_are_you_there() - S1F1/S1F2 測試
    │   ├── test_s1f3_equipment_status() - S1F3/S1F4 測試
    │   ├── test_s1f11_status_variable_namelist() - S1F11/S1F12 測試
    │   ├── test_s1f13_establish_communications() - S1F13/S1F14 測試
    │   └── test_s1f17_request_online() - S1F17/S1F18 測試
    │
    ├── Stream 2 測試方法
    │   ├── test_s2f13_equipment_constant_request() - S2F13/S2F14 測試
    │   ├── test_s2f15_new_equipment_constant() - S2F15/S2F16 測試
    │   ├── test_s2f29_ecid_namelist() - S2F29/S2F30 測試
    │   └── test_s2f41_host_command() - S2F41/S2F42 遠端指令測試
    │
    ├── Stream 5 測試方法
    │   ├── test_s5f5_list_alarms() - S5F5/S5F6 測試
    │   └── test_s5f7_list_enabled_alarms() - S5F7/S5F8 測試
    │
    ├── Stream 6 測試方法
    │   └── test_s6f15_event_report_request() - S6F15/S6F16 測試
    │
    ├── Stream 7 測試方法
    │   └── test_s7f19_pp_directory() - S7F19/S7F20 測試
    │
    ├── 測試群組方法
    │   ├── run_stream1_tests() - 執行 Stream 1 測試
    │   ├── run_stream2_tests() - 執行 Stream 2 測試
    │   ├── run_stream5_tests() - 執行 Stream 5 測試
    │   ├── run_stream6_tests() - 執行 Stream 6 測試
    │   └── run_stream7_tests() - 執行 Stream 7 測試
    │
    ├── run_all_tests() - 執行所有測試
    ├── run_basic_tests() - 執行基礎測試
    ├── wait_for_events() - 等待設備事件
    ├── print_summary() - 列印測試結果
    └── disconnect() - 中斷連線
```

## 連線流程

```
┌─────────────────────────────────────────────────────────────┐
│                      1. 建立連線                             │
├─────────────────────────────────────────────────────────────┤
│  • 建立 HsmsSettings (session_id=0x01, ACTIVE mode)         │
│  • 建立 AimGemHost 實例                                      │
│  • 呼叫 enable() 啟動主機                                   │
│  • 發送 Select.req (HSMS 控制訊息)                          │
│  • 等待 Select.rsp                                          │
│  • 自動發送 S1F13 (Establish Communications)                 │
│  • 接收 S1F14 回應                                          │
│  • 等待 COMMUNICATING 狀態                                  │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                  2. Stream 1: 基礎通訊測試                    │
├─────────────────────────────────────────────────────────────┤
│  • S1F1/S1F2 - Are You There                               │
│  • S1F3/S1F4 - Equipment Status Request                    │
│  • S1F11/S1F12 - Status Variable Namelist                  │
│  • S1F13/S1F14 - Establish Communications                 │
│  • S1F17/S1F18 - Request Online                            │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                  3. Stream 2: 設備控制測試                    │
├─────────────────────────────────────────────────────────────┤
│  • S2F13/S2F14 - Equipment Constant Request                │
│  • S2F15/S2F16 - New Equipment Constant Send               │
│  • S2F29/S2F30 - ECID Namelist                             │
│  • S2F41/S2F42 - Host Command Send (START/STOP/ABORT/PAUSE) │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                  4. Stream 5: 警報管理測試                    │
├─────────────────────────────────────────────────────────────┤
│  • S5F5/S5F6 - List Alarms                                 │
│  • S5F7/S5F8 - List Enabled Alarms                         │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                  5. Stream 6: 事件報告測試                    │
├─────────────────────────────────────────────────────────────┤
│  • S6F15/S6F16 - Event Report Request                      │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                  6. Stream 7: 配方管理測試                    │
├─────────────────────────────────────────────────────────────┤
│  • S7F19/S7F20 - Process Program Directory                │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                  7. 等待設備主動事件                         │
├─────────────────────────────────────────────────────────────┤
│  • 等待 S6F11 (事件報告)                                    │
│  • 等待 S5F1 (鬧鈴報告)                                     │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                      8. 中斷連線                             │
├─────────────────────────────────────────────────────────────┤
│  • 發送 Separate.req                                        │
│  • 呼叫 disable() 關閉連線                                  │
└─────────────────────────────────────────────────────────────┘
```

## 重要概念

### Device ID (session_id)

在 HSMS 通訊中：
- **session_id** 標識訊息的**來源**，不是目的地
- 當 Host 發送訊息時，session_id = Host 的 Device ID
- 當 Equipment 回應時，session_id = Equipment 的 Device ID

從 AIM 設備分析發現：
- AIM 設備**拒絕** Device ID = 0 的 SECS 訊息
- 因此主機必須使用非零的 Device ID (本程式使用 `0x01`)

### 連線模式

| 模式 | 說明 | 使用場景 |
|------|------|----------|
| ACTIVE | 主動發起 TCP 連線 | 主機端 (Host) |
| PASSIVE | 監聽連線請求 | 設備端 (Equipment) |

AIM 設備設定為 PASSIVE 模式，因此測試程式使用 ACTIVE 模式連線。

### SECS-II 資料型別

| 型別 | 描述 | 範例 |
|------|------|------|
| A | ASCII 字串 | `"AIMFAb"` |
| B | Binary | `0x01 0x02` |
| BOOLEAN | 布林值 | `True/False` |
| I1, I2, I4, I8 | 有號整數 (1/2/4/8 bytes) | `-100, 1000` |
| U1, U2, U4, U8 | 無號整數 | `0, 255, 65535` |
| F4, F8 | 浮點數 (4/8 bytes) | `123.45` |
| L | List (列表) | `[項目1, 項目2, ...]` |

### 回應代碼 (ACKC)

| 代碼 | 意義 |
|------|------|
| 0 | Accepted (接受) |
| 1 | Permission not granted (權限不足) |
| 2 | Length error (長度錯誤) |
| 3 | Matrix overflow (矩陣溢位) |
| 4 | Mode not supported (模式不支援) |
| 5 | Out of space (空間不足) |
| 6 | Duplicate ID (重複的 ID) |

## 測試結果範例

```
======================================================================
測試結果摘要
======================================================================
✓ PASS   CONNECT         - 連線成功
✓ PASS   S1F1/F2         - S1F1/S1F2 通訊成功
✓ PASS   S1F3/F4         - S1F3/S1F4 通訊成功
✓ PASS   S1F11/F12       - S1F11/S1F12 通訊成功
✓ PASS   S1F13/F14       - S1F13/S1F14 通訊成功
✓ PASS   S1F17/F18       - S1F17/S1F18 通訊成功
✓ PASS   S2F13/F14       - S2F13/S2F14 通訊成功
✓ PASS   S2F15/F16       - S2F15/S2F16 通訊成功
✓ PASS   S2F29/F30       - S2F29/S2F30 通訊成功
✓ PASS   S2F41/F42-START - START 指令成功
✓ PASS   S5F5/F6         - S5F5/S5F6 通訊成功
✓ PASS   S5F7/F8         - S5F7/S5F8 通訊成功
✓ PASS   S6F15/F16       - S6F15/S6F16 通訊成功
✓ PASS   S7F19/F20       - S7F19/S7F20 通訊成功
----------------------------------------------------------------------
測試結果: 14/14 通過
======================================================================
```

## secsgem 套件常用方法

### GemHostHandler 內建方法

| 方法 | 功能 | 對應 SECS 訊息 |
|------|------|----------------|
| `are_you_there()` | 設備存活檢測 | S1F1/S1F2 |
| `go_online()` | 請求上線 | S1F17/S1F18 |
| `go_offline()` | 請求離線 | S1F15/S1F16 |
| `request_sv(svid)` | 查詢狀態變數 | S1F3/S1F4 |
| `request_svs(svids)` | 查詢多個狀態變數 | S1F3/S1F4 |
| `list_svs()` | 列出狀態變數定義 | S1F11/S1F12 |
| `request_ec(ecid)` | 查詢設備常數 | S2F13/S2F14 |
| `request_ecs(ecids)` | 查詢多個設備常數 | S2F13/S2F14 |
| `set_ec({ecid: value})` | 設定設備常數 | S2F15/S2F16 |
| `set_ecs({ecid: value})` | 設定多個設備常數 | S2F15/S2F16 |
| `list_ecs()` | 列出設備常數定義 | S2F29/S2F30 |
| `list_alarms()` | 列出所有警報 | S5F5/S5F6 |
| `list_enabled_alarms()` | 列出已啟用警報 | S5F7/S5F8 |
| `enable_alarm(alid)` | 啟用警報 | S5F3/S5F4 |
| `disable_alarm(alid)` | 停用警報 | S5F3/S5F4 |
| `send_remote_command(cmd)` | 發送遠端指令 | S2F41/S2F42 |
| `get_process_program_list()` | 列出配方列表 | S7F19/S7F20 |
| `send_process_program(ppid, data)` | 傳送配方 | S7F3/S7F4 |
| `request_process_program(ppid)` | 請求配方 | S7F5/S7F6 |
| `delete_process_programs(ppids)` | 刪除配方 | S7F17/S7F18 |

## 注意事項

1. **Device ID 不能為 0**: AIM 設備會拒絕 Device ID = 0 的 SECS 訊息
2. **session_id 參數**: 在 `HsmsSettings` 中使用 `session_id` 而非 `device_id`
3. **通訊日誌**: 設定 `logging level=DEBUG` 或使用 `--debug` 參數可查看詳細通訊內容
4. **超時設定**: 根據網路狀況調整 `t3` 和 `connect_timeout`
5. **測試順序**: Stream 2/5/6/7 測試會先執行 Stream 1 建立基礎連線
6. **遠端指令**: 部分設備可能不支援所有遠端指令，請根據實際設備調整 `test_remote_commands`

## 參考文件

- [aim_default_smd.md](aim_default_smd.md) - SECS/GEM 測試案例與指令分析
- SEMI E30 - GEM (Generic Equipment Model)
- SEMI E37 - HSMS (High-Speed SECS Message Services)
- SEMI E5 - SECS-II (SECS Message Services)
