# SECS/GEM AIM 設備測試案例與指令分析

**文件版本**: 2.0
**建立日期**: 2026-01-19
**更新日期**: 2026-01-19
**資料來源**: aim_default_smd.txt (AIM SMD XML)
**設備型號**: AIMFAB
**軟體版本**: V01R01

---

## 概述

本文檔基於 `aim_default_smd.txt` 的 XML SMD (SECS Message Dictionary) 定義，完整分析 AIM 設備支援的 SECS/GEM 訊息。該設備共支援 **357 種 SECS/GEM 訊息**，涵蓋 Stream 1-17。

### 訊息總覽

| Stream | 功能描述 | 訊息數量 |
|--------|----------|----------|
| Stream 1 | 通訊建立與狀態管理 | 23 |
| Stream 2 | 設備控制與配置 | 64 |
| Stream 3 | 物料狀態 (Material Status) | 14 |
| Stream 4 | 物料傳遞 (Material Handoff) | 27 |
| Stream 5 | 警報管理 | 18 |
| Stream 6 | 資料採集與事件報告 | 30 |
| Stream 7 | 配方管理 | 36 |
| Stream 8 | 控制程式管理 | 4 |
| Stream 9 | 錯誤處理 | 7 |
| Stream 10 | 終端機通訊 | 9 |
| Stream 12 | 圖形資料處理 | 19 |
| Stream 13 | 評估控制 | 16 |
| Stream 14 | 造形控制 | 18 |
| Stream 15 | 目標物件 | 48 |
| Stream 16 | 製程工作管理 | 10 |
| Stream 17 | 資料集處理 | 14 |

---

## 目錄

1. [通訊建立與狀態管理 (Stream 1)](#一通訊建立與狀態管理-stream-1)
2. [設備控制與配置 (Stream 2)](#二設備控制與配置-stream-2)
3. [資料採集與事件報告 (Stream 6)](#三資料採集與事件報告-stream-6)
4. [警報管理 (Stream 5)](#四警報管理-stream-5)
5. [配方管理 (Stream 7)](#五配方管理-stream-7)
6. [錯誤處理 (Stream 9)](#六錯誤處理-stream-9)
7. [GEM300 物料管理 (Stream 3/4/16)](#七gem300-物料管理-stream-3416)
8. [關鍵測試案例建議](#八關鍵測試案例建議)
9. [進階測試案例](#九進階測試案例)

---

## 一、通訊建立與狀態管理 (Stream 1)

**AIM 支援訊息**: 23 種 (S1F1 - S1F20)

### 1.1 完整訊息列表

| Function | 名稱 | 方向 | Wait | 描述 |
|----------|------|------|------|------|
| S1F1 | AreYouThere | H↔E | True | Are You There Request |
| S1F2 | OnLineData | H←E | False | Data signifying that the equipment is alive |
| S1F2 | IAmHere | H→E | False | Host replies to the equipment |
| S1F3 | S1F3 | H→E | True | Selected Equipment Status Request |
| S1F4 | S1F4 | H←E | False | Selected Equipment Status Data |
| S1F5 | S1F5 | H→E | True | Formatted Status Request |
| S1F6 | S1F6 | H←E | False | Formatted Status Data |
| S1F7 | S1F7 | H→E | True | Fixed Status Request |
| S1F8 | S1F8 | H←E | False | Fixed Status Data |
| S1F9 | S1F9 | H→E | True | Material Transfer Status Request |
| S1F10 | S1F10 | H←E | False | Material Transfer Status Data |
| S1F11 | S1F11 | H→E | True | Status Variable Namelist Request |
| S1F12 | S1F12 | H←E | False | Status Variable Namelist Reply |
| S1F13 | ConnectHost | H←E | True | Establish Communications Request (設備主動) |
| S1F13 | ConnectEquip | H→E | True | Establish Communications Request (主機主動) |
| S1F14 | HostConnected | H→E | False | Establish Communications Acknowledge |
| S1F14 | EquipConnected | H←E | False | Establish Communications Acknowledge |
| S1F15 | S1F15 | H→E | True | Request OFF-LINE |
| S1F16 | S1F16 | H←E | False | Request OFF-LINE Acknowledge |
| S1F17 | S1F17 | H→E | True | Request ON-LINE |
| S1F18 | S1F18 | H←E | False | Request ON-LINE Acknowledge |
| S1F19 | S1F19 | H↔E | True | Get Attribute |
| S1F20 | S1F20 | H↔E | False | Attribute Data |

### 1.2 基礎連線測試

#### S1F1/S1F2 - Are You There
- **功能**: 確認設備存活狀態
- **方向**: H↔E (雙向)
- **Wait**: True (需等待回應)
- **用途**: 快速檢測設備是否在線
- **AIM 回應內容**: MDLN="AIMFAB", SOFTREV="V01R01"

#### S1F13/S1F14 - Establish Communications ⭐⭐⭐⭐⭐
- **功能**: 建立應用層通訊連接
- **變體**:
  - `ConnectHost` (H←E): 設備主動發起連接，DataItem 為空 List
  - `ConnectEquip` (H→E): 主機主動發起連接
- **AIM DataItem 結構**:
  ```xml
  <!-- ConnectHost 請求 -->
  <L Count="2">
    <A Count="6" ItemName="MDLN">AIMFAB</A>
    <A Count="6" ItemName="SOFTREV">V01R01</A>
  </L>

  <!-- S1F14 回應 -->
  <L Count="2">
    <B Count="1" ItemName="COMMACK">0</B>  <!-- 0=接受, 其他=拒絕 -->
    <L Count="0">...</L>  <!-- 可選的額外資訊 -->
  </L>
  ```
- **重要性**: 必須最先執行的通訊建立步驟

### 1.3 控制狀態切換

#### S1F15/S1F16 - Request OFF-LINE
- **功能**: 請求設備切換至離線狀態
- **方向**: H→E
- **Wait**: True (需等待回應)

#### S1F17/S1F18 - Request ON-LINE ⭐⭐⭐⭐
- **功能**: 請求設備切換至在線狀態
- **方向**: H→E
- **重要性**: GEM 狀態管理的核心

### 1.4 狀態變數查詢

#### S1F3/S1F4 - Selected Equipment Status Request
- **功能**: 查詢選定的設備狀態變數
- **輸入**: SVID 列表 (Status Variable ID)，最多 20 個
- **輸出**: 對應的 SV 值 (Status Variable)

#### S1F11/S1F12 - Status Variable Namelist Request
- **功能**: 查詢狀態變數的名稱與單位
- **輸入**: SVID 列表
- **輸出**: SVID, SVNAME, UNITS

### 1.5 其他狀態查詢

#### S1F5/S1F6 - Formatted Status
- 格式化狀態請求與資料

#### S1F7/S1F8 - Fixed Status
- 固定狀態請求與資料

#### S1F9/S1F10 - Material Transfer Status
- 物料傳遞狀態請求與資料

#### S1F19/S1F20 - Get Attribute
- 獲取屬性資料 (雙向)

---

## 二、設備控制與配置 (Stream 2)

**AIM 支援訊息**: 64 種 (S2F1 - S2F64)

### 2.1 完整訊息列表

| Function | 名稱 | 方向 | Wait | 描述 |
|----------|------|------|------|------|
| S2F1/S2F2 | Service Program Load Inquire | H↔E | True | 服務程式載入詢問 |
| S2F3/S2F4 | Service Program Send | H↔E | True | 服務程式傳送 |
| S2F5/S2F6 | Service Program Load Request | H↔E | True | 服務程式載入請求 |
| S2F7/S2F8 | Service Program Run Send | H→E | True | 服務程式執行 |
| S2F9/S2F10 | Service Program Results Request | H→E | True | 服務程式結果 |
| S2F11/S2F12 | Service Program Directory Request | H↔E | True | 服務程式目錄 |
| S2F13/S2F14 | Equipment Constant Request | H→E | True | 設備常數讀取 |
| S2F15/S2F16 | New Equipment Constant Send | H→E | True | 設備常數設定 |
| S2F17/S2F18 | Date and Time Request | H↔E | True | 日期時間查詢 |
| S2F19/S2F20 | Reset or Initialize Send | H→E | True | 重置或初始化 |
| S2F21/S2F22 | Remote Command Send | H→E | True | 遠端命令 |
| S2F23/S2F24 | Trace Initialize Send | H→E | True | 追蹤初始化 |
| S2F25/S2F26 | Loopback Diagnostic Request | H↔E | True | 迴路診斷 |
| S2F27/S2F28 | Initiate Processing Request | H→E | True | 啟動處理請求 |
| S2F29/S2F30 | Equipment Constant Namelist Request | H→E | True | 設備常數定義 |
| S2F31/S2F32 | Date and Time Set Request | H→E | True | 日期時間設定 |
| S2F33/S2F34 | Define Report | H→E | True | 定義報告 |
| S2F35/S2F36 | Link Event Report | H→E | True | 連結事件報告 |
| S2F37/S2F38 | Enable/Disable Event Report | H→E | True | 啟用/停用事件報告 |
| S2F39/S2F40 | Multi-block Inquire | H→E | True | 多區塊詢問 |
| S2F41/S2F42 | Host Command Send | H→E | True | 主機命令傳送 ⭐ |
| S2F43/S2F44 | Reset Spooling Streams | H→E | True | 重置 Spooling |
| S2F45/S2F46 | Define Variable Limit Attributes | H→E | True | 定義變數限制 |
| S2F47/S2F48 | Variable Limit Attribute Request | H→E | True | 變數限制查詢 |
| S2F49/S2F50 | Data Report Create Request | H→E | True | 建立資料報告 |
| S2F51/S2F52 | Data Report Delete Request | H→E | True | 刪除資料報告 |
| S2F53/S2F54 | Trace Create Request | H→E | True | 建立追蹤 |
| S2F55/S2F56 | Trace Delete Request | H→E | True | 刪除追蹤 |
| S2F57/S2F58 | Collection Event Link Request | H→E | True | 事件連結請求 |
| S2F59/S2F60 | Collection Event Unlink Request | H→E | True | 取消事件連結 |
| S2F61/S2F62 | Trace Reset Request | H→E | True | 追蹤重置 |
| S2F63/S2F64 | Enhanced Remote Command | H→E | True | 增強遠端命令 |

### 2.2 設備常數管理

#### S2F13/S2F14 - Equipment Constant Request
- **功能**: 讀取設備常數當前值
- **輸入**: ECID 列表 (Equipment Constant ID)
- **輸出**: ECV 列表 (Equipment Constant Value)
- **應用**: 讀取通訊逾時參數 T3, T5, T6

#### S2F15/S2F16 - New Equipment Constant Send
- **功能**: 設定新的設備常數值
- **輸入**: ECID-ECV 配對列表
- **回應**: EAC (0 = 接受, 其他 = 錯誤碼)
- **警告**: 需確認是否有寫入權限

#### S2F29/S2F30 - Equipment Constant Namelist Request
- **功能**: 查詢設備常數的完整定義
- **輸出**: ECID, ECNAME, ECMIN, ECMAX, ECDEF, ECUNIT
- **用途**: 取得設備常數的有效範圍與預設值

### 2.3 遠端控制指令

#### S2F41/S2F42 - Host Command Send ⭐⭐⭐⭐⭐
- **功能**: 最重要的遠端控制指令
- **AIM DataItem 結構**:
  ```xml
  <L Count="2">
    <A Count="16" ItemName="RCMD">命令名稱</A>
    <L Count="10" ItemName="CPCOUNT">
      <L Count="2">
        <A Count="16" ItemName="CPNAME">參數名</A>
        <A Count="10" ItemName="CPVAL">參數值</A>
      </L>
    </L>
  </L>
  ```
- **回應**:
  - HCACK: 命令接受狀態 (0 = 接受)
  - CPNAME-CPACK: 各參數的接受狀態
- **常用指令範例**:
  - `START`: 啟動製程
  - `STOP`: 停止製程
  - `PAUSE`: 暫停製程
  - `RESUME`: 恢復製程
  - `PP-SELECT`: 選擇配方 (參數: PPID)
  - `ABORT`: 中止製程

#### S2F63/S2F64 - Enhanced Remote Command
- 增強型遠端命令，支援更複雜的指令格式

### 2.4 時間同步

#### S2F17/S2F18 - Date and Time Request
- **名稱**: DateTimeRequest / DateTimeData
- **方向**: H↔E (雙向)
- **功能**: 請求設備的當前時間

#### S2F31/S2F32 - Date and Time Set Request
- **功能**: 設定設備的系統時間
- **回應**: ACKC (0 = 接受)
- **重要性**: ⭐⭐⭐ 確保事件時間戳記正確

### 2.5 資料採集配置

#### S2F33/S2F34 - Define Report
- **功能**: 定義報告內容
- **結構**: DATAID, RPTID, VID 列表
- **回應**: DRACK (0 = 接受)

#### S2F35/S2F36 - Link Event Report
- **功能**: 將報告連結到事件
- **結構**: DATAID, CEID, RPTID 列表
- **回應**: LRACK (0 = 接受)

#### S2F37/S2F38 - Enable/Disable Event Report
- **功能**: 啟用或停用事件報告
- **結構**: CEED, CEID 列表
- **回應**: ERACK (0 = 接受)
- **重要性**: ⭐⭐⭐⭐ 控制資料採集的開關

#### S2F57/S2F58 - Collection Event Link Request
- 事件連結請求的替代方式

#### S2F59/S2F60 - Collection Event Unlink Request
- 取消事件連結

### 2.6 追蹤與診斷

#### S2F23/S2F24 - Trace Initialize Send
- 追蹤初始化

#### S2F25/S2F26 - Loopback Diagnostic Request
- 迴路診斷測試

#### S2F39/S2F40 - Multi-block Inquire
- 多區塊傳輸詢問

### 2.7 Spooling 控制

#### S2F43/S2F44 - Reset Spooling Streams
- 重置 Spooling 串流和函數

---

## 三、資料採集與事件報告 (Stream 6)

**AIM 支援訊息**: 30 種 (S6F1 - S6F30)

### 3.1 完整訊息列表

| Function | 名稱 | 方向 | Wait | 描述 |
|----------|------|------|------|------|
| S6F1/S6F2 | Trace Data Send | H←E | True | 追蹤資料傳送 |
| S6F3/S6F4 | Discrete Variable Data Send | H←E | True | 離散變數資料 |
| S6F5/S6F6 | Multi-block Data Send Inquire | H←E | True | 多區塊資料傳送詢問 |
| S6F7/S6F8 | Data Transfer Request | H→E | True | 資料傳輸請求 |
| S6F9/S6F10 | Formatted Variable Send | H←E | True | 格式化變數傳送 |
| S6F11/S6F12 | Event Report Send | H←E | True | 事件報告傳送 ⭐ |
| S6F13/S6F14 | Annotated Event Report Send | H←E | True | 註解事件報告 |
| S6F15/S6F16 | Event Report Request | H→E | True | 事件報告請求 |
| S6F17/S6F18 | Annotated Event Report Request | H→E | True | 註解事件報告請求 |
| S6F19/S6F20 | Individual Report Request | H→E | True | 單一報告請求 |
| S6F21/S6F22 | Annotated Individual Report Request | H→E | True | 註解單一報告請求 |
| S6F23/S6F24 | Request Spooled Data | H→E | True | 請求 Spooled 資料 |
| S6F25/S6F26 | Notification Report Send | H↔E | True | 通知報告傳送 |
| S6F27/S6F28 | Trace Report Send/Request | H←E/H→E | True | 追蹤報告 |
| S6F29/S6F30 | Trace Report Request | H→E | True | 追蹤報告請求 |

### 3.2 事件報告

#### S6F11/S6F12 - Event Report Send ⭐⭐⭐⭐⭐
- **功能**: 設備主動發送事件報告
- **方向**: H←E (設備→主機)
- **Wait**: True (需等待回應)
- **AIM DataItem 結構**:
  ```xml
  <L Count="3">
    <U2 Count="1" ItemName="DATAID">0</U2>
    <U2 Count="1" ItemName="CEID">0</U2>
    <L Count="10" ItemName="RPTIDCOUNT">
      <L Count="2">
        <U2 Count="1" ItemName="RPTID">0</U2>
        <L Count="5" ItemName="VCOUNT">
          <A Count="16" ItemName="V">變數值</A>
        </L>
      </L>
    </L>
  </L>
  ```
- **應用**: GEM 資料採集的核心機制
- **回應**: ACKC6 (0 = 接受)

#### S6F13/S6F14 - Annotated Event Report Send
- **功能**: 帶有變數 ID 註解的事件報告
- **優點**: 明確標示每個值對應的變數 ID

### 3.3 資料請求

#### S6F15/S6F16 - Event Report Request
- **功能**: 主機請求特定事件的資料
- **方向**: H→E (主機→設備)
- **輸入**: CEID
- **輸出**: 與 S6F11 相同格式的報告資料

#### S6F19/S6F20 - Individual Report Request
- **功能**: 請求單一報告的當前資料
- **輸入**: RPTID
- **輸出**: V 列表 (變數值)
- **用途**: 即時查詢特定報告內容

#### S6F21/S6F22 - Annotated Individual Report Request
- **功能**: 請求帶有變數 ID 的報告資料
- **輸出**: VID-V 配對列表

### 3.4 其他資料傳輸

#### S6F1/S6F2 - Trace Data Send
- 追蹤資料傳送

#### S6F3/S6F4 - Discrete Variable Data Send
- 離散變數資料傳送

#### S6F5/S6F6 - Multi-block Data Send
- 多區塊資料傳送詢問

#### S6F7/S6F8 - Data Transfer Request
- 資料傳輸請求

#### S6F9/S6F10 - Formatted Variable Send
- 格式化變數傳送

### 3.5 Spooling 資料

#### S6F23/S6F24 - Request Spooled Data
- 請求緩衝區中的資料 (用於斷線重連後補傳)

---

## 四、警報管理 (Stream 5)

**AIM 支援訊息**: 18 種 (S5F1 - S5F18)

### 4.1 完整訊息列表

| Function | 名稱 | 方向 | Wait | 描述 |
|----------|------|------|------|------|
| S5F1/S5F2 | Alarm Report Send | H←E | True | 警報報告傳送 ⭐ |
| S5F3/S5F4 | Enable/Disable Alarm Send | H→E | True | 啟用/停用警報 |
| S5F5/S5F6 | List Alarms Request | H→E | True | 列出所有警報 |
| S5F7/S5F8 | List Enabled Alarms Request | H→E | True | 列出已啟用警報 |
| S5F9/S5F10 | Exception Post Notify | H←E | True | 異常通知 |
| S5F11/S5F12 | Exception Clear Notify | H←E | True | 異常清除通知 |
| S5F13/S5F14 | Exception Recover Request | H→E | True | 異常恢復請求 |
| S5F15/S5F16 | Exception Recovery Complete Notify | H←E | True | 異常恢復完成通知 |
| S5F17/S5F18 | Exception Recovery Abort Request | H→E | True | 異常恢復中止請求 |

### 4.2 警報報告

#### S5F1/S5F2 - Alarm Report Send ⭐⭐⭐⭐
- **功能**: 設備發送警報通知
- **方向**: H←E (設備→主機)
- **Wait**: True (需等待回應)
- **AIM DataItem 結構**:
  ```xml
  <L Count="3">
    <B Count="1" ItemName="ALCD">0</B>  <!-- 0=Set, 128=Clear -->
    <B Count="1" ItemName="ALID">0</B>  <!-- 警報 ID -->
    <A Count="80" ItemName="ALTX">警報文字描述</A>
  </L>
  ```
- **ALCD 碼值**:
  - `0`: 警報發生 (Alarm Set)
  - `1-127`: 帶特定碼的警報
  - `128`: 警報清除 (Alarm Clear)
- **回應**: ACKC5 (0 = 接受)

### 4.3 警報控制

#### S5F3/S5F4 - Enable/Disable Alarm Send
- **功能**: 啟用或停用特定警報
- **方向**: H→E
- **ALED 碼值**:
  - `0`: 停用該警報
  - `1-127`: 啟用特定級別的警報
  - `128`: 啟用全部警報

#### S5F5/S5F6 - List Alarms Request
- **功能**: 列出所有定義的警報
- **輸入**: ALID 列表 (空列表 = 全部)
- **輸出**: ALID, ALCD, ALTX 的列表

#### S5F7/S5F8 - List Enabled Alarms Request
- **功能**: 列出目前已啟用的警報
- **輸出**: 已啟用的 ALID, ALCD, ALTX 列表

### 4.4 異常管理 (Exception Management)

AIM 設備支援完整的異常恢復機制：

#### S5F9/S5F10 - Exception Post Notify
- 異常發生通知

#### S5F11/S5F12 - Exception Clear Notify
- 異常清除通知

#### S5F13/S5F14 - Exception Recover Request
- 主機請求設備進行異常恢復

#### S5F15/S5F16 - Exception Recovery Complete Notify
- 設備通知異常恢復完成

#### S5F17/S5F18 - Exception Recovery Abort Request
- 主機請求中止異常恢復程序

---

## 五、配方管理 (Stream 7)

**AIM 支援訊息**: 36 種 (S7F1 - S7F36)

### 5.1 完整訊息列表

| Function | 名稱 | 方向 | Wait | 描述 |
|----------|------|------|------|------|
| S7F1/S7F2 | Process Program Load Inquire | H↔E | True | 配方載入詢問 |
| S7F3/S7F4 | Process Program Send | H↔E | True | 配方傳送 ⭐ |
| S7F5/S7F6 | Process Program Request | H↔E | True | 配方請求 |
| S7F7/S7F8 | Process Program ID Request | H←E | True | 配方 ID 請求 |
| S7F9/S7F10 | Material/Process Matrix Request | H↔E | True | 物料/製程矩陣 |
| S7F11/S7F12 | Matrix Update Send | H→E | True | 矩陣更新 |
| S7F13/S7F14 | Matrix Entry Send | H→E | True | 矩陣項目傳送 |
| S7F15/S7F16 | Matrix Mode Select | H→E | True | 矩陣模式選擇 |
| S7F17/S7F18 | Delete Process Program | H→E | True | 刪除配方 |
| S7F19/S7F20 | Program Directory Request | H→E | True | 配方目錄請求 |
| S7F21/S7F22 | Process Capabilities Request | H→E | True | 製程能力請求 |
| S7F23/S7F24 | Formatted Process Program | H↔E | True | 格式化配方傳送 |
| S7F25/S7F26 | Formatted Program Request | H↔E | True | 格式化配方請求 |
| S7F27/S7F28 | Program Verification Send | H←E | True | 配方驗證傳送 |
| S7F29/S7F30 | Program Verification Inquire | H←E | True | 配方驗證詢問 |
| S7F31/S7F32 | Verification Request | H→E | True | 驗證請求 |
| S7F33/S7F34 | Program Available Request | H↔E | True | 配方可用性請求 |
| S7F35/S7F36 | Program for Mid$ Request | H↔E | True | Mid$ 配方請求 |

### 5.2 配方傳輸

#### S7F1/S7F2 - Process Program Load Inquire
- **功能**: 配方下載前的詢問
- **方向**: H↔E (雙向)
- **輸入**: PPID, LENGTH
- **回應**: PPGNT (0 = 允許, 其他 = 拒絕)

#### S7F3/S7F4 - Process Program Send ⭐⭐⭐⭐
- **功能**: 配方下載傳送
- **方向**: H↔E (雙向)
- **AIM DataItem 結構**:
  ```xml
  <L Count="2">
    <A Count="16" ItemName="PPID">配方 ID</A>
    <B Count="256" ItemName="PPBODY">配方本體</B>
  </L>
  ```
- **回應**: ACKC7 (0 = 接受)

#### S7F5/S7F6 - Process Program Request
- **功能**: 配方上傳請求
- **方向**: H↔E (雙向)
- **輸入**: PPID
- **輸出**: PPID + PPBODY

### 5.3 配方管理

#### S7F17/S7F18 - Delete Process Program Send
- **功能**: 刪除配方
- **方向**: H→E
- **輸入**: PPID 列表
- **回應**: ACKC7

#### S7F19/S7F20 - Program Directory Request
- **功能**: 列出設備中所有配方
- **方向**: H→E
- **輸出**: PPID 列表

#### S7F23/S7F24 - Formatted Process Program Send
- **功能**: 使用結構化格式傳送配方
- **結構**: PPID, MDLN, SOFTREV, CCODE-PPARM 列表
- **優點**: 格式統一,易於驗證

### 5.4 配方驗證

#### S7F27/S7F28 - Program Verification Send
- 配方驗證資料傳送

#### S7F29/S7F30 - Program Verification Inquire
- 配方驗證詢問

#### S7F31/S7F32 - Verification Request
- 驗證請求

---

## 六、錯誤處理 (Stream 9)

**AIM 支援訊息**: 7 種 (S9F1 - S9F13)

| Function | 名稱 | 方向 | Wait | 描述 |
|----------|------|------|------|------|
| S9F1 | Unrecognized Device ID | H←E | False | 無效設備 ID |
| S9F3 | Unrecognized Stream Type | H←E | False | 無效 Stream |
| S9F5 | Unrecognized Function Type | H←E | False | 無效 Function |
| S9F7 | Illegal Data | H←E | False | 非法資料 |
| S9F9 | Transaction Timer Timeout | H←E | False | 交易逾時 |
| S9F11 | Data Too Long | H←E | False | 資料過長 |
| S9F13 | Conversation Timeout | H←E | False | 會話逾時 |

### 測試方法

#### S9F1 - Unrecognized Device ID
- 發送錯誤的 Device ID
- 預期: 收到 S9F1

#### S9F3 - Unrecognized Stream Type
- 發送不支援的 Stream (如 S99F1)
- 預期: 收到 S9F3

#### S9F5 - Unrecognized Function Type
- 發送不支援的 Function (如 S1F99)
- 預期: 收到 S9F5

#### S9F7 - Illegal Data
- 發送格式錯誤的資料項目
- 預期: 收到 S9F7

#### S9F9 - Transaction Timer Timeout
- 發送 Primary Message 但不回應 Secondary
- 等待超過 T3
- 預期: 收到 S9F9

---

## 七、GEM300 物料管理 (Stream 3/4/16)

### 7.1 Stream 3 - Material Status (14 種)

| Function | 描述 |
|----------|------|
| S3F1/S3F2 | Material Location Request |
| S3F3/S3F4 | ... |
| S3F5/S3F6 | Material Found Notice |
| S3F11/S3F12 | Material ID Request |

**應用場景**: Carrier (載具) 管理、Wafer (晶圓) 追蹤

### 7.2 Stream 4 - Material Handoff (27 種)

| Function | 描述 |
|----------|------|
| S4F1/S4F2 | Ready to Load/Unload |
| S4F3 | Load Port Transfer Command |
| S4F19/S4F20 | Transfer Job Create |
| S4F21/S4F22 | Transfer Job Command |

**應用場景**: 自動化物料搬運、Load Port 管理

### 7.3 Stream 16 - Process Job Management (10 種)

| Function | 描述 |
|----------|------|
| S16F1/S16F2 | Create Job |
| S16F3/S16F4 | Job Assignment |
| S16F5/S16F6 | Job Command |
| S16F7/S16F8 | Job Event Report |

**應用場景**: 批次處理管理、複雜製程控制

---

## 八、關鍵測試案例建議

### 階段 1: 連線建立 🔌

**目標**: 建立穩定的 SECS/GEM 通訊連接

```
測試步驟:
1. 發送 S1F13 建立通訊
   - 檢查點: 收到 S1F14
   - 驗證: COMMACK = 0
   - 失敗處理: 檢查設備 ID, 重試機制

2. 發送 S1F1 測試設備回應
   - 檢查點: 收到 S1F2 在 T3 時間內
   - 驗證: MDLN = "AIMFAB", SOFTREV = "V01R01"
   - 失敗處理: 確認 HSMS 連接狀態

3. 查詢設備狀態
   - 發送 S1F3 (SVID = 控制狀態相關)
   - 驗證設備處於已知狀態
```

**預期結果**: 
- 通訊狀態: Enabled & Communicating
- 設備可回應基本查詢

---

### 階段 2: 狀態切換 🔄

**目標**: 驗證 GEM 控制狀態模型運作正常

```
測試步驟:
1. 確認初始狀態
   - 查詢 SVID (控制狀態)
   - 預期: Equipment Offline 或 Host Offline

2. 發送 S1F17 請求 Online
   - 檢查點: 收到 S1F18
   - 驗證: ONLACK = 0
   - 失敗處理: 檢查離線原因

3. 驗證狀態轉換
   - 發送 S1F3 查詢控制狀態 SVID
   - 驗證: 狀態 = Online-Local 或 Online-Remote

4. 請求遠端控制權 (若在 Local)
   - 使用 S2F41 或設備特定指令
   - 驗證: 進入 Online-Remote 狀態
```

**預期結果**:
- 控制狀態: Online-Remote
- 可接受遠端控制指令

---

### 階段 3: 資料採集配置 📊

**目標**: 建立完整的事件驅動資料採集機制

```
測試步驟:
1. 定義報告 (S2F33)
   輸入:
   - DATAID = 1
   - RPTID = 100
   - VID = [1, 2, 3]  // 溫度, 壓力, 狀態
   
   驗證:
   - 收到 S2F34, DRACK = 0

2. 連結事件到報告 (S2F35)
   輸入:
   - DATAID = 1
   - CEID = 1000  // 製程開始事件
   - RPTID = [100]
   
   驗證:
   - 收到 S2F36, LRACK = 0

3. 啟用事件 (S2F37)
   輸入:
   - CEED = True
   - CEID = [1000, 1001, 1002]  // 開始, 結束, 警報
   
   驗證:
   - 收到 S2F38, ERACK = 0

4. 驗證配置
   - 發送 S6F15 請求事件資料
   - 確認報告格式正確
```

**預期結果**:
- 報告定義成功
- 事件連結正確
- 事件已啟用

---

### 階段 4: 觸發與驗證 🚀

**目標**: 驗證完整的事件報告流程

```
測試步驟:
1. 觸發動作 (S2F41)
   輸入:
   - RCMD = "START"
   - CPNAME = ["PPID"], CPVAL = ["RECIPE001"]
   
   驗證:
   - 收到 S2F42, HCACK = 0
   - 設備開始執行

2. 接收事件報告 (S6F11)
   預期接收:
   - CEID = 1000 (製程開始)
   - RPTID = 100
   - V = [溫度值, 壓力值, 狀態值]
   
   動作:
   - 回應 S6F12, ACKC6 = 0
   - 記錄資料到資料庫

3. 監控製程執行
   持續接收:
   - 製程中間事件 (若有定義)
   - 警報事件 (若觸發)
   
4. 製程結束
   預期接收:
   - CEID = 1001 (製程結束)
   - 最終參數值
```

**預期結果**:
- 所有預期事件都被觸發
- 資料完整且格式正確
- 無遺漏或重複報告

---

### 階段 5: 警報測試 🚨

**目標**: 驗證警報系統運作正常

```
測試步驟:
1. 查詢警報定義 (S5F5)
   輸入: 空 ALID 列表 (查詢全部)
   
   驗證:
   - 收到 S5F6 含警報列表
   - 記錄 ALID, ALTX

2. 配置警報過濾 (S5F3)
   啟用關鍵警報:
   - ALED = 128 (全部啟用)
   - ALID = 特定警報 ID
   
   停用資訊型警報:
   - ALED = 0
   - ALID = 低優先級警報

3. 觸發警報條件
   方法:
   - 模擬異常 (如設定溫度超限)
   - 或使用測試指令

4. 接收警報 (S5F1)
   驗證:
   - ALCD = 0 或 1-127 (Set)
   - ALID 正確
   - ALTX 描述清楚
   
   動作:
   - 回應 S5F2, ACKC5 = 0

5. 清除警報
   恢復正常條件
   
   預期接收:
   - S5F1, ALCD = 128 (Clear)
   - 相同 ALID
```

**預期結果**:
- 警報正確觸發
- Set/Clear 配對完整
- 警報文字描述準確

---

### 階段 6: 配方管理測試 📋

**目標**: 驗證配方上傳/下載功能

```
測試步驟:
1. 列出現有配方 (S7F19)
   驗證:
   - 收到 S7F20 含 PPID 列表

2. 下載新配方
   a. 發送 S7F1 詢問
      - PPID = "TEST_RECIPE_001"
      - LENGTH = 配方大小
   
   b. 收到 S7F2
      - 驗證 PPGNT = 0
   
   c. 發送 S7F3 傳送配方
      - PPID + PPBODY
   
   d. 收到 S7F4
      - 驗證 ACKC7 = 0

3. 驗證配方
   - 發送 S7F5 請求上傳
   - 比對 PPBODY 是否一致

4. 選擇配方 (使用 S2F41)
   - RCMD = "PP-SELECT"
   - CPNAME = ["PPID"]
   - CPVAL = ["TEST_RECIPE_001"]

5. 刪除測試配方 (S7F17)
   - 清理測試資料
```

**預期結果**:
- 配方下載成功
- 內容完整無誤
- 可正常選擇使用

---

## 九、進階測試案例

### 9.1 壓力測試

#### 高頻事件測試
```
測試條件:
- 啟用多個高頻事件 (> 10 events/sec)
- 每個事件含大量變數 (> 50 VIDs)

驗證項目:
- 無資料遺失
- 訊息順序正確
- 系統穩定性
```

#### 長時間穩定性測試
```
測試條件:
- 連續運行 > 24 小時
- 模擬實際生產負載

監控項目:
- 記憶體洩漏
- 連接斷線重連
- 資料完整性
```

#### 異常恢復測試
```
測試場景:
1. 網路斷線後重連
   - 驗證 Spooling 機制 (S6F23/S6F24)
   - 確認歷史資料補傳

2. 設備重啟
   - 驗證狀態恢復
   - 確認配置保存

3. 主機重啟
   - 驗證設備等待重連
   - 確認資料緩衝
```

---

## 十、測試工具建議

### 10.1 推薦的測試框架

#### Python - secsgem
```python
# 使用 secsgem 套件
import secsgem

# 優點:
# - 開源免費
# - 支援 HSMS/SECS-II
# - 包含 GEM 實作
# - Python 社群活躍
```

#### C# - Secs4Net
```csharp
// 使用 Secs4Net 套件
using Secs4Net;

// 優點:
// - 效能優異
// - 支援 async/await
// - 商業應用成熟
```

### 10.2 測試環境建置

```
建議架構:
[測試主機] <--HSMS--> [設備模擬器] <--HSMS--> [被測設備]

工具:
- Wireshark: 封包分析
- SECS/GEM Monitor: 即時訊息監控
- 日誌記錄系統: 完整追蹤
```

---

## 十一、常見問題與除錯指南

### 11.1 連線問題

**問題**: S1F13 無回應
```
檢查項目:
1. HSMS 連線狀態 (是否 Selected)
2. Device ID 是否正確
3. T6 逾時設定
4. 防火牆設定
```

**問題**: 頻繁斷線重連
```
可能原因:
1. T7 (Not Selected Timeout) 過短
2. Linktest 機制未啟用
3. 網路不穩定

解決方案:
- 調整 T7 參數
- 啟用定期 Linktest (S1F1)
- 檢查網路設備
```

### 11.2 資料採集問題

**問題**: S6F11 事件未觸發
```
診斷步驟:
1. 確認事件已啟用 (S2F37, CEED=True)
2. 確認報告已定義 (S2F33)
3. 確認連結正確 (S2F35)
4. 檢查觸發條件是否滿足
```

**問題**: 資料格式錯誤
```
檢查項目:
1. VID 定義是否一致
2. 資料型別是否正確 (I4, F4, A...)
3. List 結構是否完整
```

### 11.3 控制問題

**問題**: S2F41 被拒絕 (HCACK ≠ 0)
```
常見原因:
1. 設備不在 Online-Remote 狀態
2. 命令名稱錯誤
3. 參數不正確或缺少必要參數
4. 設備當前狀態不允許該命令

解決方案:
- 檢查控制狀態
- 參考設備文件確認命令格式
- 使用 S2F41 的 CPACK 定位錯誤參數
```

---

## 十二、附錄

### A. 常用資料型別對照表

| SECS-II 型別 | 描述 | 範例 |
|-------------|------|------|
| A | ASCII 字串 | "RECIPE001" |
| B | Binary | 0x01 0x02 |
| BOOLEAN | 布林值 | True/False |
| I1, I2, I4, I8 | 有號整數 (1/2/4/8 bytes) | -100, 1000 |
| U1, U2, U4, U8 | 無號整數 | 0, 255, 65535 |
| F4, F8 | 浮點數 (4/8 bytes) | 123.45, 3.14159 |
| L | List (列表) | [項目1, 項目2, ...] |
| X | Byte Stream | 位元組串流 |

### B. 常見 ACKC 代碼

| 代碼 | 意義 |
|------|------|
| 0 | Accepted (接受) |
| 1 | Permission not granted (權限不足) |
| 2 | Length error (長度錯誤) |
| 3 | Matrix overflow (矩陣溢位) |
| 4 | Mode not supported (模式不支援) |
| 5 | Out of space (空間不足) |
| 6 | Duplicate ID (重複的 ID) |

### C. GEM 狀態轉換圖

```
通訊狀態:
Disabled → Enabled → Not Communicating → Communicating

控制狀態:
Offline → Online-Local ↔ Online-Remote

處理狀態:
Idle ↔ Processing
     ↔ Maintenance
```

### D. AIM 設備資訊

```
設備型號: AIMFAB
軟體版本: V01R01
支援訊息總數: 357 種
支援 Stream 數: 17 種 (Stream 1-17)
```

---

## 文件修訂歷史

| 版本 | 日期 | 修訂內容 | 作者 |
|------|------|----------|------|
| 1.0 | 2026-01-19 | 初始版本建立 | AI Assistant |
| 2.0 | 2026-01-19 | 根據 aim_default_smd.txt XML 完整分析更新 | AI Assistant |

---

**文件結束**