<?php
/* model.php — 節能模型核心 (與 Excel / 前端 solver 同一套邏輯)
 * 電力kW = BHP*0.746/馬達效率 ; 單位電耗 = 24*kW/出水量 ; 並聯=各台相加
 * 選泵 = 窮舉 4泵×(停機+40~60Hz)，在「總出水≥需求」下取「總kW最小」。
 */
require_once __DIR__.'/db.php';

function params(){ static $p=null; if($p===null){ $p=[];
  foreach(q("SELECT k,v FROM params") as $r) $p[$r['k']]=(float)$r['v']; } return $p; }

function pumps_all(){ return q("SELECT * FROM pumps ORDER BY short_id")->fetchAll(); }

/* 各泵現場曲線狀態：freq -> [Q,kW,SEC]，整數Hz直接命中 */
function pump_states($pid){ static $cache=[]; if(isset($cache[$pid]))return $cache[$pid];
  $st=[]; foreach(q("SELECT freq_hz,flow_cmd,kw,sec,head_m,bhp,eff_pct FROM pump_curve
                     WHERE pump_id=? AND src='field' ORDER BY freq_hz",[$pid]) as $r){
    $st[(int)round($r['freq_hz'])]=['Q'=>(float)$r['flow_cmd'],'kW'=>(float)$r['kw'],'SE'=>(float)$r['sec'],
        'H'=>(float)$r['head_m'],'BHP'=>(float)$r['bhp'],'EFF'=>(float)$r['eff_pct']];
  } return $cache[$pid]=$st; }

function operating_point($pid,$hz){ $st=pump_states($pid); $hz=(int)round($hz);
  if(isset($st[$hz])) return ['pump'=>$pid,'hz'=>$hz]+$st[$hz];
  $ks=array_keys($st); sort($ks); $hz=max($ks[0],min(end($ks),$hz)); return ['pump'=>$pid,'hz'=>$hz]+$st[$hz]; }

function combo($pairs){ $Q=0;$kW=0;$mem=[];
  foreach($pairs as $pr){ $o=operating_point($pr[0],$pr[1]); $Q+=$o['Q']; $kW+=$o['kW']; $mem[]=$o; }
  return ['members'=>$mem,'Q'=>round($Q),'kW'=>round($kW,1),'SE'=>$Q>0?round(24*$kW/$Q,4):null]; }

/* 窮舉選泵：回傳最省組合 */
function solve($demand,$allowP1=false){
  if($demand<=0) return ['sel'=>[],'Q'=>0,'kW'=>0,'SE'=>null,'empty'=>true];
  $pumps=[]; foreach(pumps_all() as $p){ if(!$allowP1 && $p['short_id']==='P1') continue; $pumps[]=$p['pump_id']; }
  $opts=[]; foreach($pumps as $pid){ $o=[null]; foreach(array_keys(pump_states($pid)) as $hz) $o[]=$hz; $opts[$pid]=$o; }
  $best=null;
  $rec=function($i,$Q,$kW,$pick) use(&$rec,$pumps,$opts,$demand,&$best){
    if($i===count($pumps)){ if($Q>=$demand){ if($best===null||$kW<$best['kW']-1e-6||(abs($kW-$best['kW'])<1e-6&&$Q<$best['Q']))
        $best=['Q'=>$Q,'kW'=>$kW,'pick'=>$pick]; } return; }
    $pid=$pumps[$i];
    foreach($opts[$pid] as $hz){ $o=$hz===null?['Q'=>0,'kW'=>0]:operating_point($pid,$hz);
      $rec($i+1,$Q+$o['Q'],$kW+$o['kW'],array_merge($pick,[[$pid,$hz]])); } };
  $rec(0,0,0,[]);
  if($best===null){ // 超出能力 -> 全60Hz
    $Q=0;$kW=0;$pick=[]; foreach($pumps as $pid){ $o=operating_point($pid,60);$Q+=$o['Q'];$kW+=$o['kW'];$pick[]=[$pid,60]; }
    $best=['Q'=>$Q,'kW'=>$kW,'pick'=>$pick,'over'=>true]; }
  $sel=[]; foreach($best['pick'] as $pr){ if($pr[1]!==null) $sel[$pr[0]]=$pr[1]; }
  return ['sel'=>$sel,'Q'=>round($best['Q']),'kW'=>round($best['kW'],1),
          'SE'=>$best['Q']>0?round(24*$best['kW']/$best['Q'],4):null,'over'=>$best['over']??false]; }

/* 依時間判斷台電計費時段 */
function current_period(){ $h=(int)date('G');
  if($h>=16 && $h<22) return ['尖峰','tariff_peak'];
  if($h<9) return ['離峰','tariff_offpeak'];
  return ['半尖峰','tariff_halfpeak']; }

/* 產生操作建議(白話指令 + 理由) */
function recommend($demand,$allowP1=false){
  $P=params(); list($per,$rk)=current_period(); $rate=$P[$rk]??0; $r=solve($demand,$allowP1);
  $short=fn($pid)=>explode('_',$pid)[0];
  $list=[]; foreach($r['sel'] as $pid=>$hz) $list[]=$short($pid)."@{$hz}Hz";
  $reasons=[]; 
  $reasons[]="目前為〔$per〕時段，台電約 ".number_format($rate,2)." 元/度。";
  $reasons[]="需求約 ".number_format($demand)." CMD，需 ".count($r['sel'])." 台滿足。";
  if(isset($r['sel']['P2_150HP'])&&!isset($r['sel']['P1_150HP'])) $reasons[]="需求高於 2,600 CMD，150HP 選效率較佳的 P2、不啟用已衰退的 P1。";
  if(isset($r['sel']['P3_100HP'])&&isset($r['sel']['P4_100HP'])) $reasons[]="100HP 雙機分流：P3 偏高流量、P4 偏低流量，各取較佳效率點。";
  elseif(isset($r['sel']['P4_100HP'])) $reasons[]="低流量區由 P4 承擔(其低頻效率最佳)。";
  $reasons[]="各泵頻率取『滿足供水下總軸功率最低』之點，避免無效做功。";
  $cmd="建議運轉：".implode(' ＋ ',$list)."，預估 ".number_format($r['kW'],1)." kW、單位電耗 ".($r['SE']??'—')." kWh/m³。";
  $warn=null;
  if(!empty($r['over'])) $warn="需求超過機組在60Hz總供水能力，已顯示全機上限；實務需評估增設機組。";
  elseif(isset($r['sel']['P1_150HP'])) $warn="此解動用備用且衰退的 P1，建議改以 P2＋100HP 滿足需求。";
  $night = ($per==='離峰' && isset($r['sel']['P3_100HP'])) ? "P3 夜間頻率 57/60Hz 待廠商確認。" : null;
  return ['period'=>$per,'rate'=>$rate,'result'=>$r,'command'=>$cmd,'reasons'=>$reasons,'warn'=>$warn,'night_note'=>$night]; }
