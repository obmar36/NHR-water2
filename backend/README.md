# NHR 馬達節能監控平台 — 名間第一加壓站（完整專案）

一個把 **MySQL（資料庫）→ PHP（解析/計算）→ HTML（前端）** 串接起來的完整專案。
以名間第一加壓站的實測資料為樣本，呈現節能監控與操作建議。

> **兩條設計鐵則**（依需求）
> 1. **前端只呈現「真實資料格式」內有的數據**，不無中生有。
> 2. **目前沒有單泵電表/流量計**，所以單泵實測（流量、功率、軸承溫度、振動）**不假裝有，而是明確標示「需取得此數據」**；裝錶後自動點亮。

---

## 一、資料怎麼串起來（白話）

```
 現場水量計(300/400mm)、台電/台水電錶、SCADA
        │  原始匯出檔 / 即時點位
        ▼
 ① MySQL 資料庫        db/schema.sql 先建好 17 張表（四層）
        │
        ▼
 ② PHP 解析 + 計算      php/api.php、php/model.php、php/ingest.php
   ‧ ingest.php：把原始匯出檔(流量/用電CSV)解析入庫
   ‧ model.php ：現場曲線查表 → 窮舉選最省泵組 → 算 kW/單位電耗/成本/碳排
   ‧ api.php   ：把計算好的結果以 JSON 回給前端；缺口資料一律回 null
        │  JSON
        ▼
 ③ HTML 前端           web/index.html
   ‧ KPI、互動 solver(需求→操作建議)、曲線、交叉點、趨勢/驗證、電價計算
   ‧ 三種資料標籤：即時SCADA / 模型推估 / 需取得
```

---

## 二、資料分層（這決定了前端能顯示什麼）

| 層 | 內容 | 資料表 | 前端呈現方式 |
|---|---|---|---|
| **第0層 靜態參考** | 泵規格、現場曲線、電價、排程、規則、參數、資料來源 | `pumps` `pump_curve` `tou_periods` `demand_tiers` `schedule_pump` `params` `op_rules` `caveats` `data_sources` | 直接顯示 |
| **第1層 已收集歷史** | 管線流量(日)、總用電(日)、月度台電/台水 | `flow_daily` `power_daily` `power_monthly` | 趨勢圖、KPI、月度驗證 |
| **第2層 SCADA 即時** | 配水池水位、母管壓力、站級電氣、**各泵頻率/狀態** | `scada_station` `pump_live` | 標 **即時SCADA** |
| **第3層 資料缺口** | **單泵流量、單泵電表、軸承溫度、振動** | `pump_meter`（**刻意留空**） | 標 **需取得**，不顯示假值 |
| 輸出層 | 每日KPI、操作建議紀錄 | `daily_kpi` `recommendations_log` | 由上述計算 |

- 各泵的「出水量/用電/單位電耗」在前端標 **模型推估**（由頻率＋現場曲線算出，非實測）。
- 一旦 `pump_meter` 有資料（裝錶後），前端會自動改顯示單泵實測。

---

## 三、怎麼部署（給工程同仁）

1. **建資料庫**：在 MySQL 執行 `db/schema.sql`（它會自動載入 `db/seed.sql`，含全部靜態資料＋112 天歷史樣本）。
   ```bash
   mysql -u root -p < db/schema.sql
   ```
2. **設定連線**：編輯 `php/config.php`，填入資料庫 host / 帳 / 密。
3. **架 PHP**：把 `php/` 放到支援 PHP 8 + PDO_MySQL 的網站根目錄。
4. **開前端**：把 `web/index.html` 放到同站台（與 `php/` 同層，前端預設抓 `../php/api.php`），用瀏覽器開啟。
   - 未接後端時，前端會用內建的離線示範資料先顯示（方便先看版面）。

---

## 四、匯入未來的真實資料（PHP 解析）

`php/ingest.php` 解析「目前實際會收到的格式」：

```bash
# 管線流量(台水水量計明細表轉CSV)：月/日, 累積值00:00, 累積值24:00, 每日出水量, ...
php ingest.php flow 300mm 2025 path/to/300.csv
php ingest.php flow 400mm 2025 path/to/400.csv
# 每日總用電：日期, kWh
php ingest.php power path/to/power_daily.csv
# 月度用電：年月, 出水量, 台電kWh, 台水kWh, 階段
php ingest.php monthly path/to/monthly.csv
```

匯入後呼叫 `api.php?action=compute_kpi&date=YYYY-MM-DD` 重算當日 KPI。
（單泵流量/電力無此資料來源，故無對應匯入——這正是第3層的缺口。）

---

## 五、API 一覽（前端串接點）

| 端點 | 回傳 |
|---|---|
| `api.php?action=overview` | 各泵(即時頻率+推估性能+缺口)、SCADA、最新KPI、月度、參數 |
| `api.php?action=daily` | 每日單位電耗趨勢 |
| `api.php?action=monthly` | 月度台電/台水 + 模型驗證 |
| `api.php?action=curve&pump=P3_100HP` | 單泵出廠/現場曲線 |
| `api.php?action=solve&demand=8000&allowP1=0` | 選泵 solver：最省組合＋操作指令＋理由 |
| `api.php?action=rules` / `sources` / `gaps` | 操作規則 / 資料來源 / 資料缺口清單 |

---

## 六、誠實揭露（務必留意，勿在報告中淡化）

- ⚠ **夜間 P3 頻率 57/60Hz 尚未定版**：報告文字 57、時段配置圖 60；本專案暫定 **57Hz**，待廠商/現場確認。
- ⚠ **台水監控錶 ≠ 台電帳單**：4月 122,509 vs 97,360、5月 112,610 vs 91,280，單位電耗基準差約 0.09，原因未釐清；前端並列雙基準。
- ⚠ **無單泵計量**：單泵性能為現場曲線推估，非實測；需裝單泵流量計＋電表＋感測器才能做單機劣化診斷。
- ⚠ **「估計年省電費」為估算**（SE降幅×年水量×混合電價權重），非帳單實數。
- 💡 **計費端再優化**：本站作業習慣「尖峰」(0730–1400＋1700–2230) ≠ 台電計費尖峰(僅 16–22)；把日間用電對齊計費半尖峰可再降費。
- 電價/碳排為前瞻規劃用，確切電價別、契約容量請以台電帳單為準。

---

## 七、檔案索引

```
nhr_platform/
├── README.md
├── db/
│   ├── schema.sql      建表(17張, 四層) + 自動 SOURCE seed.sql
│   └── seed.sql        靜態資料 + 112天歷史樣本 (自動產生)
├── php/
│   ├── config.php      資料庫連線(請改)
│   ├── db.php          PDO 連線
│   ├── model.php       模型核心(曲線查表/窮舉選泵/建議)
│   ├── api.php         JSON API(前端串接)
│   └── ingest.php      原始資料解析器
├── web/
│   └── index.html      前端(藍圖風 + solver + 圖表 + 三種資料標籤)
└── tools/
    ├── data.json       模型資料(種子與前端後備之來源)
    └── build_html.py   前端產生器(嵌入data.json)
```

**外部參數已查證**：電力排碳係數 114年度 0.467（產業 0.466，能源署 2026/6/2）；台電高壓三段式夏月尖峰 9.39、基本電費 223.6 元/瓩（114/10/1）。
