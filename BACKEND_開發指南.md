# 後端開發指南（給 Claude / 工程師完善後端用）

本平台前端已完成，資料層集中、可直接接後端。本文件說明**資料模型、前端期望的資料形狀、API 合約、資料接入架構**，讓你能把後端（MySQL + PHP，或改用任何語言）補完。

---

## 0. 一句話現況
- **前端**：完整可用（`frontend/index.html`，React + 瀏覽器端 Babel，多支 .jsx）。目前用**內建真實資料**（名間第一加壓站 v1.0 模型，已去識別化為「示範加壓站」）跑離線示範。
- **後端**：`backend/`（PHP + MySQL）為**鷹架**，已有 schema、seed、model、api、ingest 雛形，**尚未完善**。
- **目標**：把後端補完，讓前端改吃後端 API，並支援歷史批次匯入 + 持續接入。

---

## 1. 站台與設備（領域模型）
示範加壓站（PS-01）：清水池 → 配水池。**4 台變頻泵**：

| 顯示編號 | 內部 fid | 馬力 | 出口管 | 馬達滿載效率 | 角色 | 改善後頻率 |
|---|---|---|---|---|---|---|
| P1 | P3_100HP | 100HP | 300mm | 84.1% | 夜間主要 / 全天 | 57Hz |
| P2 | P4_100HP | 100HP | 300mm | 84.1% | 夜間輔助 | 51Hz |
| P3 | P2_150HP | 150HP | 400mm | 84.3% | 日間保底 | 55Hz |
| P4 | P1_150HP | 150HP | 400mm | 84.3% | 備用（現場衰退） | — |

> 注意：前端「顯示編號」與「內部 fid」是刻意分離的（fid 綁定真實曲線資料，顯示編號可改）。後端資料表沿用 fid（`P1_150HP` 等）。

**節能模型核心**：不是親和定律，而是**現場實測效能曲線查表/內插**（本站高靜揚程 ~80m，理論法會高估節能）。公式：
- 電力 kW = BHP × 0.746 / 馬達滿載效率
- 單位電耗 SEC (kWh/m³) = 24 × kW / 出水量(CMD)
- 並聯 = 各台相加
- 選泵 = 窮舉 4泵 ×（停機 + 40~60Hz），在「總出水 ≥ 需求」下取「總 kW 最小」

---

## 2. 前端資料層（後端要產生的資料形狀）
**所有數值集中在 `frontend/station/stationData.jsx` 與 `stationData2.jsx`。** 後端只要產生同形狀的 JSON，前端元件不需改。關鍵物件：

### 2.1 `DATA`（靜態 + 歷史，現由 `backend/tools/data.json` 提供）
```jsonc
{
  "field": { "P1_150HP": [ {"Hz":40,"H":79,"Q":434.4,"BHP":35.43,"EFF":14.76,"kW":31.35,"SE":1.73}, ... 40~60Hz ], "P2_150HP":[...], "P3_100HP":[...], "P4_100HP":[...] },
  "factory": { "150HP":[6點 {H,Q,BHP,EFF}], "100HP":[6點] },
  "meta": { "P1_150HP": {"label":"150HP P4","hp":150,"eff":0.843,"pipe":"400mm","role":"備用","roleHz":null,"status":"現場衰退 −2539 CMD","statusType":"bad","factory":"150HP"}, ... },
  "order": ["P3_100HP","P4_100HP","P2_150HP","P1_150HP"],   // 顯示順序
  "crossover": {"150HP":2600,"100HP":3400},
  "tiers": [{"name":"離峰","q":5000,"pumps":1,"q300":3300,"q400":1200}, ...],
  "monthly": [{"m":"3月","flow":258932,"kwh_tp":99040,"kwh_tw":null,"se_tp":0.382,"se_tw":null,"phase":"改善前"}, ...],
  "validation": [{"sc":"改善前","cfg":"P1@60 + P2@60 + P4@60","kw":259.3,"q":14014,"se":0.444,"ref":"台電 3/4月..."}, ...],
  "daily": [ ["03/21",6161,1393,7554,null], ... 112天 [date,q300,q400,total,kwh] ],
  "tariff": {"peak":9.39,"halfpeak":5.85,"offpeak":2.53,"basic":223.6,"co2":0.467,"note":"..."},
  "best": [{"p":"150HP P4","q60":4430,"se60":0.517,"minSE":"51Hz / 0.492","peakEff":"55Hz / 53.9%"}, ...],
  "tou": [{"k":"離峰","time":"00:00–09:00","rateKey":"offpeak"}, ...],
  "opRules": [{"t":"...","d":"..."}],
  "caveats": [{"lv":"warn|bad|info","t":"...","d":"..."}]
}
```

### 2.2 每台泵的即時/推估欄位（前端 `buildMotor` 產生，後端要對應）
- **即時SCADA（規劃）**：`freq`(Hz)、`status`(run/standby)
- **模型推估**（由 freq + field 曲線查表）：`power_kw`、`flow_cmd`、`head_m`、`eff_pct`、`bhp`、`sec_kwh_m3`、`rpm`
- **需取得（單泵計量，缺口）**：`current_a`、`bearing_c`、`vib_mm_s`（目前 null；裝錶後填）
- **模擬值**（DEMO 用）：`sim:{ meter_kw, meter_flow, meter_sec, current_a, bearing_drv, bearing_nondrv, vib_mm_s, winding_c, runtime_h }`

### 2.3 `stationData2.jsx`：GUIDANCE（操作建議）、CHAT_CANNED（AI 問答）、ROLES/USERS/AUDIT（RBAC）

---

## 3. API 合約（前端串接點，沿用 `backend/php/api.php`）
前端目前讀內建資料；接後端時，把這些 action 回成上面的形狀即可：

| 端點 | 回傳 |
|---|---|
| `api.php?action=overview` | 各泵(即時 freq + 推估性能 + 缺口) + SCADA + 最新 KPI + 月度 + 參數 |
| `api.php?action=daily` | 每日單位電耗趨勢（`daily`） |
| `api.php?action=monthly` | 月度台電/站內 + 模型驗證 |
| `api.php?action=curve&pump=P3_100HP` | 單泵出廠/現場曲線（`field`/`factory`） |
| `api.php?action=solve&demand=8000&allowP1=0` | 選泵 solver：最省組合 + 操作指令 + 理由 |
| `api.php?action=rules` / `sources` / `gaps` | 操作規則 / 資料來源 / 資料缺口清單 |

> `backend/php/model.php` 已實作 `solve()`、`operating_point()`、`recommend()`（與前端同一套邏輯），可直接沿用。

---

## 4. 資料接入架構（要補完的重點）
**來源不是直接進 MySQL，中間要有解析/正規化(ingest)層。** 路徑：

```
多來源(多頻率) → 解析·正規化(ingest，打 時間戳＋回報頻率＋品質標籤) → MySQL(依頻率分表) → 模型/分析 → 前端
```

### 4.1 兩種端口（分開設計）
- **歷史批次匯入（bulk import）**：把既有 .xls / 帳單 / PDF 整批解析入庫。**這是目前資料的來源方式。** 對應 `backend/php/ingest.php`。
- **持續接入**：入庫後依各來源頻率持續接（日批次 / 月批次 / SCADA 即時串流＝規劃）。

### 4.2 各來源回報頻率（入庫前要分類）
| 來源 | 頻率 | 接入方式 | 階段 |
|---|---|---|---|
| 出廠曲線 / 馬達規格 | 一次性(靜態) | 文件數位化 | 現況 |
| 現場效能曲線 | 一次性(實測) | 文件數位化 | 現況 |
| 管線流量 300/400mm | 日 | 批次匯出 .xls | 現況 |
| 站內監控錶用電 | 日 | 批次匯出 | 現況 |
| 台電帳單 | 月 | 批次匯入 | 現況 |
| 電價/碳排 | 年度/公告 | 外部參照 | 現況 |
| 水位/壓力/各泵頻率 | 即時(秒) | SCADA 串接 | **規劃** |
| 單泵流量/電表/軸溫/振動 | 即時(秒) | 感測器+電表 | **缺口** |

> 每筆資料入庫時帶「時間戳＋回報頻率＋品質(actual/filled/reference/missing/abnormal)」標籤，混合頻率才能正確聚合（日→月、即時→日）。

### 4.3 資料成熟度（現況 vs 規劃）
- L0 靜態參考、L1 已收集歷史 = **現況已具備**（批次匯出 Excel）
- L2 SCADA 即時 = **規劃導入**（尚未串接，目前以批次資料替代）
- L3 單泵計量 = **缺口**（待裝錶）

---

## 5. 後端 TODO（建議完成順序）
1. **建庫**：`mysql -u root -p < backend/db/schema.sql`（會自動 SOURCE seed.sql，含 17 表 + 全部靜態資料 + 112 天歷史）。
2. **連線**：改 `backend/php/config.php`。
3. **補 ingest.php**：完善各來源解析器（流量 .xls、用電、月度），統一打標籤入庫。設計**歷史批次匯入端點** + **持續接入端點**。
4. **補 api.php**：把第 3 節各 action 接到 DB 查詢 + model.php 計算，回成第 2 節 JSON 形狀。
5. **前端切換**：`frontend/index.html` 目前讀內建資料；改為 fetch `php/api.php?action=...` 覆蓋（原 nhr_platform 的 web/index.html 有 `fetch(API)` 範例可參考 `backend/web/index.html`）。
6. **（未來）SCADA 即時**：接 OPC UA / MQTT 點位 → 寫入 `scada_station` / `pump_live` 表 → api overview 帶出即時 freq/status。
7. **（裝錶後）單泵計量**：`pump_meter` 表由空轉有 → 前端「需取得」自動點亮為實測（前端已預留 sim/實際切換）。

---

## 6. 誠實揭露（後端與報表都要留意，勿淡化）
- ⚠ 夜間 100HP 主底頻率 57/60Hz 尚未定版（前端暫定 57Hz）。
- ⚠ 站內監控錶 ≠ 台電帳單（單位電耗基準差約 0.09），口徑不同，絕對值不可混用。
- ⚠ 無單泵計量：單泵性能為現場曲線推估，非實測。
- ⚠ 現場曲線為一次性實測，非連續監測；長期應每台加裝流量+壓力計。
- 成本/碳排為估算；確切以台電帳單時段電價與契約容量為準。

---

## 7. 檔案索引
```
handoff/
├── README_交付說明.md         本包說明
├── BACKEND_開發指南.md        ← 你正在看的這份
├── frontend/                  完整前端（可直接 serve）
│   ├── index.html
│   ├── station/*.jsx          ★ 資料層 + 元件
│   ├── schematic/MotorDiagram.jsx
│   └── app/ (css/fonts/assets)
└── backend/                   PHP+MySQL 鷹架（待完善）
    ├── db/schema.sql, seed.sql
    ├── php/config.php, db.php, model.php, api.php, ingest.php
    ├── web/index.html          後端版前端（含 fetch 範例）
    └── tools/data.json, build_html.py
```
