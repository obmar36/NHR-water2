-- =====================================================================
-- NHR 馬達節能監控平台 — 名間第一加壓站  |  MySQL 資料庫結構 (schema)
-- 設計原則：資料表「只對應真實存在的資料格式」。前端不呈現超出這些格式的資料。
--
-- 資料分層：
--   第0層 靜態參考  : 泵浦規格 / 現場曲線 / 電價 / 排程 / 規則 / 參數 / 資料來源
--   第1層 已收集歷史: 管線流量(日) / 總用電(日) / 月度台電·台水    ← 來自實際匯出檔
--   第2層 SCADA即時 : 配水池水位 / 母管壓力 / 站級電氣 / 各泵頻率狀態  ← SCADA 點位
--   第3層 資料缺口  : 單泵流量 / 單泵電表(功率) / 軸承溫度 / 振動      ← 目前【無】此數據
--   輸出層         : 每日KPI / 操作建議紀錄                          ← 由上述計算
-- =====================================================================
SET NAMES utf8mb4;
CREATE DATABASE IF NOT EXISTS nhr_mingjian DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE nhr_mingjian;

-- ============ 第0層 靜態參考 ============

-- 泵浦主檔
CREATE TABLE pumps (
  pump_id     VARCHAR(12) PRIMARY KEY,            -- P1_150HP ...
  short_id    VARCHAR(4),                         -- P1 P2 P3 P4
  label       VARCHAR(24),                        -- 150HP P1
  hp          INT,
  line        VARCHAR(8),                         -- 400mm / 300mm
  inlet       VARCHAR(16),                        -- 上進水 / 下進水
  motor_eff   DECIMAL(4,3),                       -- 馬達滿載效率 0.843 / 0.841
  role        VARCHAR(24),                        -- 備用 / 日間保底 / 夜間主要 / 夜間輔助
  rec_freq    DECIMAL(4,1),                       -- 建議頻率 (NULL=備用)
  status_type VARCHAR(8),                         -- ok / warn / bad  (顯示色)
  health_note VARCHAR(48)                         -- 現場 vs 出廠狀態
) ENGINE=InnoDB COMMENT='泵浦規格主檔(靜態)';

-- 效能曲線：現場 40-60Hz(每台21點) + 出廠6點。kW/SEC 一併存好供前端直接畫。
CREATE TABLE pump_curve (
  pump_id  VARCHAR(12),
  src      VARCHAR(8),                            -- field(現場) / factory(出廠)
  freq_hz  DECIMAL(4,1),                          -- 出廠點以 0/-1.. 佔位
  head_m   DECIMAL(6,2),
  flow_cmd DECIMAL(8,1),
  bhp      DECIMAL(7,2),
  eff_pct  DECIMAL(5,2),
  kw       DECIMAL(7,2),                          -- = bhp*0.746/motor_eff
  sec      DECIMAL(6,4),                          -- 單位電耗 = 24*kw/flow_cmd
  PRIMARY KEY (pump_id, src, freq_hz),
  FOREIGN KEY (pump_id) REFERENCES pumps(pump_id)
) ENGINE=InnoDB COMMENT='效能曲線(靜態, 一次性實測)';

-- 台電三段式時間電價 (114/10/1 高壓夏月)
CREATE TABLE tou_periods (
  tier       VARCHAR(8) PRIMARY KEY,              -- 尖峰 / 半尖峰 / 離峰
  time_desc  VARCHAR(48),
  rate_ntd   DECIMAL(6,3)                         -- 元/度
) ENGINE=InnoDB COMMENT='時間電價(靜態, 可調)';

-- 水量需求分層
CREATE TABLE demand_tiers (
  tier    VARCHAR(8) PRIMARY KEY,                 -- 離峰 / 半尖峰 / 尖峰
  q300    INT, q400 INT, q_total INT, n_pumps INT
) ENGINE=InnoDB COMMENT='需求分層(靜態)';

-- 運轉排程(每時段每泵)
CREATE TABLE schedule_pump (
  period    VARCHAR(16),                          -- 離峰(夜間) / 日間
  pump_id   VARCHAR(12),
  freq_hz   DECIMAL(4,1),
  mode      VARCHAR(12),                          -- 保底 / 操作水位 / 備用
  level_lo  DECIMAL(4,2), level_hi DECIMAL(4,2),
  note      VARCHAR(48),
  PRIMARY KEY (period, pump_id),
  FOREIGN KEY (pump_id) REFERENCES pumps(pump_id)
) ENGINE=InnoDB COMMENT='時段排程(靜態)';

-- 系統參數 (電價/碳/交叉點/健康門檻 等 key-value)
CREATE TABLE params (
  k     VARCHAR(32) PRIMARY KEY,
  v     DECIMAL(12,4),
  note  VARCHAR(120)
) ENGINE=InnoDB COMMENT='系統參數(可調)';

-- 操作規則 / 工程備註
CREATE TABLE op_rules (
  id      INT AUTO_INCREMENT PRIMARY KEY,
  title   VARCHAR(40),
  detail  VARCHAR(255)
) ENGINE=InnoDB COMMENT='操作規則(靜態)';

-- 資料限制 caveats (誠實揭露, 含分級)
CREATE TABLE caveats (
  id      INT AUTO_INCREMENT PRIMARY KEY,
  level   VARCHAR(8),                             -- bad / warn / info
  title   VARCHAR(48),
  detail  VARCHAR(255)
) ENGINE=InnoDB COMMENT='資料限制揭露';

-- 資料治理：逐段來源與品質標籤
CREATE TABLE data_sources (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  segment      VARCHAR(48),
  source_file  VARCHAR(80),
  source_type  VARCHAR(24),                       -- raw_meter_export / field_test / external_ref ...
  data_quality VARCHAR(12),                       -- actual / filled / abnormal / reference
  note         VARCHAR(120)
) ENGINE=InnoDB COMMENT='資料來源與品質(治理)';

-- ============ 第1層 已收集歷史資料 (來自實際匯出檔，PHP 解析入庫) ============

-- 管線每日流量 (300mm / 400mm 水量計：累積值 + 每日出水量)  ← 對應 .xls 匯出格式
CREATE TABLE flow_daily (
  d         DATE,
  line      VARCHAR(8),                           -- 300mm / 400mm
  cum_m3    DECIMAL(12,1),                        -- 累積值(可空)
  daily_m3  DECIMAL(10,1),                        -- 每日出水量
  estimated TINYINT DEFAULT 0,                    -- 1=斷訊推估(原始檔紅字)
  PRIMARY KEY (d, line)
) ENGINE=InnoDB COMMENT='第1層: 管線日流量(實際匯出)';

-- 每日總用電 (集合式電錶/監控；3/21 起)  ← 站級總量，非單泵
CREATE TABLE power_daily (
  d    DATE PRIMARY KEY,
  kwh  DECIMAL(10,1)
) ENGINE=InnoDB COMMENT='第1層: 每日站級總用電(實際)';

-- 月度用電 (台電帳單 / 台水監控錶)  ← 兩種口徑並列
CREATE TABLE power_monthly (
  ym            VARCHAR(8) PRIMARY KEY,           -- 2025-03 ...
  flow_m3       DECIMAL(12,1),                    -- 供水平台月出水量
  kwh_taipower  DECIMAL(12,1),                    -- 台電帳單
  kwh_monitor   DECIMAL(12,1),                    -- 台水監控錶(可空)
  phase         VARCHAR(8)                        -- 改善前 / 改善後
) ENGINE=InnoDB COMMENT='第1層: 月度用電(台電/台水)';

-- ============ 第2層 SCADA 即時點位 (SCADA 已有；接入後即時帶入) ============

-- 站級即時電氣 + 水位 + 壓力
CREATE TABLE scada_station (
  ts             DATETIME PRIMARY KEY,
  m2_level_m     DECIMAL(5,2),                    -- 名間二配水池水位
  header_kg      DECIMAL(5,2),                    -- 母管出水壓力 Kg/cm2
  total_kw       DECIMAL(8,1),                    -- 站級總功率
  voltage_v      DECIMAL(6,1), current_a DECIMAL(7,1), pf DECIMAL(4,2)
) ENGINE=InnoDB COMMENT='第2層: SCADA站級即時點位';

-- 各泵即時頻率/狀態 (SCADA 可提供；非電表)
CREATE TABLE pump_live (
  ts       DATETIME,
  pump_id  VARCHAR(12),
  freq_hz  DECIMAL(4,1),                          -- 運轉頻率(設定值)
  status   VARCHAR(8),                            -- run / standby
  PRIMARY KEY (ts, pump_id),
  FOREIGN KEY (pump_id) REFERENCES pumps(pump_id)
) ENGINE=InnoDB COMMENT='第2層: SCADA各泵頻率/狀態';

-- ============ 第3層 資料缺口 (目前【無】此數據；保留表結構並標示需取得) ============
-- ⚠ 重要：本表預期長期為空。前端讀到空值時，顯示「需取得此數據（待裝單泵流量計+電表+感測器）」，
--         不得以推估值冒充實測。裝錶後由 PHP 寫入，前端自動點亮單機實測診斷。
CREATE TABLE pump_meter (
  ts        DATETIME,
  pump_id   VARCHAR(12),
  flow_cmd  DECIMAL(8,1),                         -- 需: 單泵流量計
  power_kw  DECIMAL(7,1),                         -- 需: 單泵電表
  bearing_c DECIMAL(5,1),                         -- 需: 軸承溫度感測器
  vib_mms   DECIMAL(5,2),                         -- 需: 振動感測器
  PRIMARY KEY (ts, pump_id),
  FOREIGN KEY (pump_id) REFERENCES pumps(pump_id)
) ENGINE=InnoDB COMMENT='第3層[待取得]: 單泵實測, 目前無資料';

-- ============ 輸出層 (由第1/2層計算) ============

CREATE TABLE daily_kpi (
  d            DATE PRIMARY KEY,
  flow_m3      DECIMAL(10,1),                     -- 300+400
  kwh          DECIMAL(10,1),
  unit_energy  DECIMAL(6,4),                      -- kWh/m3
  cost_ntd     DECIMAL(12,1),
  co2_kg       DECIMAL(10,1),
  saving_pct   DECIMAL(5,2)                       -- vs 基準0.47
) ENGINE=InnoDB COMMENT='輸出: 每日KPI(計算)';

CREATE TABLE recommendations_log (
  id        BIGINT AUTO_INCREMENT PRIMARY KEY,
  ts        DATETIME,
  period    VARCHAR(8),
  demand    INT,
  recommend VARCHAR(255),
  kw        DECIMAL(8,1),
  sec       DECIMAL(6,4),
  applied   TINYINT DEFAULT 0,
  operator  VARCHAR(40)
) ENGINE=InnoDB COMMENT='輸出: 操作建議稽核紀錄';

-- 載入種子資料 (靜態 + 已收集歷史樣本)
SOURCE seed.sql;
