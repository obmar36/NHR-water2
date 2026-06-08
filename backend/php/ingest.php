<?php
/* ingest.php — 解析「現有資料格式」的原始匯出檔並寫入資料庫
 * 支援目前實際會收到的格式：
 *   1) 管線流量匯出 (台水「水量計每日累積值及出水量明細表」轉 CSV)
 *      欄位範例: 月/日, 累積值00:00, 累積值24:00, 每日出水量m3, [推估], [差異]
 *   2) 每日總用電 CSV: 日期, kWh
 *   3) 月度用電 CSV: 年月, 出水量, 台電kWh, 台水kWh, 階段
 *
 * 用法(命令列):  php ingest.php flow  300mm 2025 path/to/300.csv
 *               php ingest.php power      path/to/power_daily.csv
 *               php ingest.php monthly    path/to/monthly.csv
 * 用法(HTTP POST): ?type=flow&line=300mm&year=2025  body=CSV文字
 *
 * ※ 本檔只處理上述真實格式；單泵流量/電力無此資料來源，故無對應匯入。
 */
require_once __DIR__.'/db.php';

function parse_flow_csv($text,$line,$year){
  $n=0;
  foreach(preg_split('/\r?\n/',$text) as $ln){
    $c=array_map('trim',str_getcsv($ln));
    if(count($c)<4) continue;
    if(!preg_match('#^(\d{1,2})/(\d{1,2})$#',$c[0],$mm)) continue;        // 月/日
    $d=sprintf('%s-%02d-%02d',$year,$mm[1],$mm[2]);
    $cum = is_numeric(str_replace(',','',$c[2])) ? (float)str_replace(',','',$c[2]) : null;
    $daily = (float)str_replace(',','',$c[3]);
    $est = (stripos($ln,'推估')!==false || stripos($ln,'紅字')!==false) ? 1 : 0;
    q("INSERT INTO flow_daily (d,line,cum_m3,daily_m3,estimated) VALUES (?,?,?,?,?)
       ON DUPLICATE KEY UPDATE cum_m3=VALUES(cum_m3),daily_m3=VALUES(daily_m3),estimated=VALUES(estimated)",
      [$d,$line,$cum,$daily,$est]); $n++;
  }
  return $n;
}
function parse_power_daily_csv($text){
  $n=0; foreach(preg_split('/\r?\n/',$text) as $ln){ $c=array_map('trim',str_getcsv($ln));
    if(count($c)<2||!preg_match('#\d{4}-\d{2}-\d{2}#',$c[0])) continue;
    q("INSERT INTO power_daily (d,kwh) VALUES (?,?) ON DUPLICATE KEY UPDATE kwh=VALUES(kwh)",
      [$c[0],(float)str_replace(',','',$c[1])]); $n++; } return $n;
}
function parse_monthly_csv($text){
  $n=0; foreach(preg_split('/\r?\n/',$text) as $ln){ $c=array_map('trim',str_getcsv($ln));
    if(count($c)<3||!preg_match('#\d{4}-\d{2}#',$c[0])) continue;
    $tw=isset($c[3])&&$c[3]!==''?(float)str_replace(',','',$c[3]):null;
    q("INSERT INTO power_monthly (ym,flow_m3,kwh_taipower,kwh_monitor,phase) VALUES (?,?,?,?,?)
       ON DUPLICATE KEY UPDATE flow_m3=VALUES(flow_m3),kwh_taipower=VALUES(kwh_taipower),
       kwh_monitor=VALUES(kwh_monitor),phase=VALUES(phase)",
      [$c[0],(float)str_replace(',','',$c[1]),(float)str_replace(',','',$c[2]),$tw,$c[4]??null]); $n++; } return $n;
}

if(php_sapi_name()==='cli'){
  $t=$argv[1]??''; 
  if($t==='flow'){ $line=$argv[2];$year=$argv[3];$txt=file_get_contents($argv[4]);
    echo "flow $line: ".parse_flow_csv($txt,$line,$year)." 列\n"; }
  elseif($t==='power'){ echo "power_daily: ".parse_power_daily_csv(file_get_contents($argv[2]))." 列\n"; }
  elseif($t==='monthly'){ echo "monthly: ".parse_monthly_csv(file_get_contents($argv[2]))." 列\n"; }
  else echo "用法: php ingest.php flow 300mm 2025 file.csv | power file.csv | monthly file.csv\n";
}else{
  header('Content-Type: application/json; charset=utf-8');
  $t=$_GET['type']??''; $body=file_get_contents('php://input'); $r=0;
  if($t==='flow') $r=parse_flow_csv($body,$_GET['line']??'300mm',$_GET['year']??date('Y'));
  elseif($t==='power') $r=parse_power_daily_csv($body);
  elseif($t==='monthly') $r=parse_monthly_csv($body);
  echo json_encode(['ok'=>true,'type'=>$t,'rows'=>$r],JSON_UNESCAPED_UNICODE);
}
