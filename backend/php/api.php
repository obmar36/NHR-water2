<?php
/* api.php — 前端串接的 JSON 介面
 * GET ?action=overview | daily | monthly | curve&pump=P2_150HP | solve&demand=8000&allowP1=0
 *        | rules | sources | gaps | compute_kpi&date=2025-05-20
 * 原則：只回傳真實存在的資料；單泵實測等缺口一律回 null 並在 gaps 列出。
 */
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
require_once __DIR__.'/model.php';
function out($x){ echo json_encode($x,JSON_UNESCAPED_UNICODE); exit; }

$a=$_GET['action']??'overview';
try{
switch($a){

case 'overview':
  // 各泵：靜態規格 + SCADA即時頻率/狀態 + 由現場曲線推估之性能(標示推估) + 單泵實測(缺口=null)
  $live=[]; foreach(q("SELECT pl.* FROM pump_live pl JOIN (SELECT pump_id,MAX(ts) mx FROM pump_live GROUP BY pump_id) t
                       ON pl.pump_id=t.pump_id AND pl.ts=t.mx") as $r) $live[$r['pump_id']]=$r;
  $meterCnt=(int)q("SELECT COUNT(*) c FROM pump_meter")->fetch()['c'];
  $pumps=[];
  foreach(pumps_all() as $p){
    $pid=$p['pump_id']; $lv=$live[$pid]??null;
    $running=$lv && $lv['status']==='run'; $hz=$running?(float)$lv['freq_hz']:null;
    $est=$running?operating_point($pid,$hz):null;
    $pumps[]=[
      'pump_id'=>$pid,'short'=>$p['short_id'],'label'=>$p['label'],'hp'=>(int)$p['hp'],
      'line'=>$p['line'],'role'=>$p['role'],'rec_freq'=>$p['rec_freq']!==null?(float)$p['rec_freq']:null,
      'status_type'=>$p['status_type'],'health'=>$p['health_note'],
      'live'=>['freq_hz'=>$hz,'status'=>$lv['status']??'unknown'],                 // SCADA(真實)
      'estimated'=>$est?['Q'=>$est['Q'],'kW'=>$est['kW'],'EFF'=>$est['EFF'],'SE'=>$est['SE']]:null, // 模型推估
      'measured'=>null,                                                            // 單泵實測=缺口(無資料)
    ];
  }
  $station=q("SELECT * FROM scada_station ORDER BY ts DESC LIMIT 1")->fetch()?:null;
  $kpi=q("SELECT * FROM daily_kpi ORDER BY d DESC LIMIT 1")->fetch()?:null;
  $monthly=q("SELECT * FROM power_monthly ORDER BY ym")->fetchAll();
  out(['station_meta'=>['name'=>'名間第一加壓站','code'=>'WTP-MJ01','district'=>'台水第四區 · 南投營運所',
        'window'=>'2025/03/21–07/10'],
       'pumps'=>$pumps,'scada'=>$station,'kpi_latest'=>$kpi,'monthly'=>$monthly,
       'params'=>params(),'per_pump_meter_available'=>$meterCnt>0]);

case 'daily':
  out(['daily'=>q("SELECT d,flow_m3,kwh,unit_energy,saving_pct FROM daily_kpi ORDER BY d")->fetchAll()]);

case 'monthly':
  $m=q("SELECT * FROM power_monthly ORDER BY ym")->fetchAll();
  // 模型驗證情境(用 solver 重算)
  $base=combo([['P1_150HP',60],['P3_100HP',60],['P4_100HP',60]]);
  $day =combo([['P2_150HP',55],['P3_100HP',57],['P4_100HP',51]]);
  $night=combo([['P3_100HP',60],['P4_100HP',51]]);
  out(['monthly'=>$m,'validation'=>[
     ['sc'=>'改善前','cfg'=>'P1@60+P3@60+P4@60','kw'=>$base['kW'],'q'=>$base['Q'],'se'=>$base['SE'],'ref'=>'台電3/4月 0.382–0.383'],
     ['sc'=>'改善後·日間','cfg'=>'P2@55+P3@57+P4@51','kw'=>$day['kW'],'q'=>$day['Q'],'se'=>$day['SE'],'ref'=>'—'],
     ['sc'=>'改善後·夜間','cfg'=>'P3@60+P4@51','kw'=>$night['kW'],'q'=>$night['Q'],'se'=>$night['SE'],'ref'=>'—'],
     ['sc'=>'改善後·加權','cfg'=>'日62%/夜38%','kw'=>null,'q'=>null,'se'=>0.40,'ref'=>'台電5月 0.343'],
  ]]);

case 'curve':
  $pid=$_GET['pump']??'P3_100HP';
  $f=q("SELECT freq_hz,head_m,flow_cmd,bhp,eff_pct,kw,sec FROM pump_curve WHERE pump_id=? AND src='field' ORDER BY freq_hz",[$pid])->fetchAll();
  $fac=q("SELECT head_m,flow_cmd,bhp,eff_pct FROM pump_curve WHERE pump_id=? AND src='factory' ORDER BY freq_hz",[$pid])->fetchAll();
  out(['pump'=>$pid,'field'=>$f,'factory'=>$fac]);

case 'solve':
  $demand=(float)($_GET['demand']??8000); $allowP1=!empty($_GET['allowP1']);
  out(recommend($demand,$allowP1));

case 'rules':
  out(['rules'=>q("SELECT title,detail FROM op_rules ORDER BY id")->fetchAll(),
       'caveats'=>q("SELECT level,title,detail FROM caveats ORDER BY FIELD(level,'bad','warn','info')")->fetchAll()]);

case 'sources':
  out(['sources'=>q("SELECT segment,source_file,source_type,data_quality,note FROM data_sources ORDER BY id")->fetchAll()]);

case 'gaps':
  // 資料缺口：data_sources 標 missing + 確認 pump_meter 是否仍為空
  $miss=q("SELECT segment,note FROM data_sources WHERE data_quality='missing'")->fetchAll();
  $cnt=(int)q("SELECT COUNT(*) c FROM pump_meter")->fetch()['c'];
  out(['per_pump_meter_available'=>$cnt>0,
       'gaps'=>[
         ['item'=>'單泵流量計','enables'=>'每台實際出水量、單機水力效率','status'=>$cnt>0?'有':'需取得'],
         ['item'=>'單泵電表(功率)','enables'=>'每台實際用電、單機單位電耗','status'=>$cnt>0?'有':'需取得'],
         ['item'=>'軸承溫度感測器','enables'=>'機械劣化早期預警','status'=>'需取得'],
         ['item'=>'振動感測器','enables'=>'不平衡/軸承/空蝕偵測','status'=>'需取得'],
       ],'note'=>'目前僅站級台電/台水電錶＋管線流量；單泵性能為由現場曲線推估，非實測。']);

case 'compute_kpi': // 由 flow_daily + power_daily 重算某日 KPI 寫回
  $d=$_GET['date']??date('Y-m-d'); $P=params();
  $f=(float)(q("SELECT SUM(daily_m3) s FROM flow_daily WHERE d=?",[$d])->fetch()['s']??0);
  $k=q("SELECT kwh FROM power_daily WHERE d=?",[$d])->fetch();
  $kwh=$k?(float)$k['kwh']:null;
  $ue=($f>0&&$kwh)?round($kwh/$f,4):null;
  $sav=$ue?round(($P['baseline_measured']-$ue)/$P['baseline_measured']*100,2):null;
  $co2=$kwh?round($kwh*$P['co2_kg_kwh'],1):null;
  q("INSERT INTO daily_kpi (d,flow_m3,kwh,unit_energy,co2_kg,saving_pct) VALUES (?,?,?,?,?,?)
     ON DUPLICATE KEY UPDATE flow_m3=VALUES(flow_m3),kwh=VALUES(kwh),unit_energy=VALUES(unit_energy),
     co2_kg=VALUES(co2_kg),saving_pct=VALUES(saving_pct)",[$d,$f,$kwh,$ue,$co2,$sav]);
  out(['ok'=>true,'date'=>$d,'flow_m3'=>$f,'kwh'=>$kwh,'unit_energy'=>$ue,'saving_pct'=>$sav]);

default: out(['error'=>'unknown action',
  'actions'=>['overview','daily','monthly','curve','solve','rules','sources','gaps','compute_kpi']]);
}
}catch(Throwable $e){ http_response_code(500); out(['error'=>$e->getMessage()]); }
