<?php
/* db.php — PDO 連線 (單例) */
function db(){
  static $pdo=null;
  if($pdo===null){
    $c=require __DIR__.'/config.php';
    $pdo=new PDO("mysql:host={$c['host']};dbname={$c['name']};charset={$c['charset']}",
                 $c['user'],$c['pass'],
                 [PDO::ATTR_ERRMODE=>PDO::ERRMODE_EXCEPTION,
                  PDO::ATTR_DEFAULT_FETCH_MODE=>PDO::FETCH_ASSOC]);
  }
  return $pdo;
}
function q($sql,$args=[]){ $s=db()->prepare($sql); $s->execute($args); return $s; }
