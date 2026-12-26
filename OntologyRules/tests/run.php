<?php
require __DIR__ . '/../src/RuleChecker.php';
$c = OntologyRules\RuleChecker::fromFile( __DIR__ . '/../rules.json' );
$live = json_decode( file_get_contents( $argv[1] ), true );
$n = 0;
foreach ( $live as $id => $cl ) { foreach ( $c->check( $id, $cl ) as $b ) { echo "LIVE BROKEN $b\n"; $n++; } }
$add = static fn ( $id, $p, $v ) => $c->check( $id, array_merge_recursive( $live[$id] ?? [], [ $p => [ $v ] ] ) );
$no = [ ['Q252','P39','Q227'],['Q252','P1','Q87'],['Q227','P52','Q249'],['Q246','P24','Q9'],['Q246','P23','Q135'],['Q1','P17','Q130'],['Q9','P17','Q222'],['Q109','P1','Q32'],['Q109','P1','Q6'],['Q109','P25','Q5'],['','P1','Q6'],['Q5','P1','Q6'],['Q3','P1','Q32'],['Q1','P1','Q8'],['Q1','P10','Q2'],['','P2','Q6'],['','P2','Q81'],['Q33','P1','Q32'],['','P1','Q81'],['','P1','Q111'],['Q4','P41','Q109'],['Q2','P39','Q1'],['Q2','P10','Q3'],['','P5','Q1'],['','P1','Q150'],['','P39','Q136'],['','P1','Q137'],['Q163','P1','Q81'],['','P44','Q94'],['','P1','Q168'],['Q183','P39','Q167'],['Q184','P39','Q169'],['Q3','P1','Q166'],['Q109','P1','Q166'],['','P48','x'],['Q196','P50','Q190'],['Q196','P49','x'] ];
foreach ( $no as [$i,$p,$v] ) { if ( !$add( $i, $p, $v ) ) { echo "MISSED $i $p $v\n"; $n++; } }
foreach ( [ ['','P1','Q32'],['','P1','Q84'],['','P1','Q166'],['Q61','P24','Q48'] ] as [$i,$p,$v] ) { if ( $b = $add( $i, $p, $v ) ) { echo "WRONG $i $p $v $b[0]\n"; $n++; } }
$x = $live['Q54']; unset( $x['P1'] ); if ( !$c->check( 'Q54', $x ) ) { echo "MISSED removal\n"; $n++; }
if ( !$c->check( 'Q3', [] ) ) { echo "MISSED blanking\n"; $n++; }
echo count( $live ), " live entities, ", count( $no ) + 2, " forbidden cases, $n failures\n"; exit( (int)( $n > 0 ) );
