<?php
/**
 * Tests of RuleChecker against the live repository.
 * Usage: php tests/run.php ENTITIES.json, where ENTITIES.json is {id: entity JSON} as wbgetentities gives it
 * (report/fetch.py writes one to report/cache/entities.json). Exit 1 on any failure.
 */
require __DIR__ . '/../src/RuleChecker.php';
use OntologyRules\RuleChecker;

$n = 0;
$fail = static function ( string $m ) use ( &$n ) { echo "$m\n"; $n++; };
$root = __DIR__ . '/../../rules.json';
if ( is_file( $root ) && json_decode( file_get_contents( $root ), true ) !== json_decode( file_get_contents( __DIR__ . '/../rules.json' ), true ) ) {
	$fail( 'OUT OF SYNC: OntologyRules/rules.json differs from rules.json' );
}
$c = RuleChecker::fromFile( __DIR__ . '/../rules.json' );
$live = [];
foreach ( json_decode( file_get_contents( $argv[1] ), true, 512, JSON_THROW_ON_ERROR ) as $id => $e ) {
	$live[$id] = RuleChecker::statementsFromJson( $e['claims'] ?? [] );
}
$sup = static fn ( string $id ): array => array_column( $live[$id]['P2'] ?? [], 'v' );
foreach ( $live as $id => $st ) {
	foreach ( $c->check( $id, $st, $sup ) as $b ) {
		$fail( "LIVE BROKEN $b" );
	}
}
$st = static fn ( string $v, array $q = [] ): array => [ 'v' => $v, 'q' => $q ];
$with = static function ( string $id, string $p, array $s ) use ( $live ): array {
	$x = $live[$id] ?? [];
	$x[$p][] = $s;
	return $x;
};
$add = static fn ( $id, $p, $v ) => $c->check( $id, $with( $id, $p, $st( $v ) ), $sup );

// each must be refused
$no = [ ['Q252','P39','Q227'],['Q252','P1','Q87'],['Q227','P52','Q249'],['Q246','P24','Q9'],['Q246','P23','Q135'],['Q1','P17','Q130'],['Q9','P17','Q222'],['Q109','P1','Q32'],['Q109','P1','Q6'],['Q109','P25','Q5'],['','P1','Q6'],['Q5','P1','Q6'],['Q3','P1','Q32'],['Q1','P1','Q8'],['Q1','P10','Q2'],['','P2','Q6'],['','P2','Q81'],['Q33','P1','Q32'],['','P1','Q81'],['','P1','Q111'],['Q4','P41','Q109'],['Q2','P39','Q1'],['Q2','P10','Q3'],['','P5','Q1'],['','P1','Q150'],['','P39','Q136'],['','P1','Q137'],['Q163','P1','Q81'],['','P44','Q93'],['','P1','Q168'],['Q183','P39','Q167'],['Q184','P39','Q169'],['Q3','P1','Q166'],['Q109','P1','Q166'],['','P48','x'],['Q196','P50','Q190'],['Q196','P49','x'],
	['','P78','x'],['Q1093','P81','Q7945'],['','P77','Q7942'],['Q7536','P2','Q7537'],['Q924','P1','Q32'] ];
foreach ( $no as [$i, $p, $v] ) {
	if ( !$add( $i, $p, $v ) ) {
		$fail( "MISSED $i $p $v" );
	}
}
// each must pass
foreach ( [ ['','P1','Q32'],['','P1','Q84'],['','P1','Q166'],['Q61','P24','Q48'],['Q161','P44','Q93'] ] as [$i, $p, $v] ) {
	if ( $b = $add( $i, $p, $v ) ) {
		$fail( "WRONG $i $p $v: $b[0]" );
	}
}
// exact values: Q3 may keep only some of P12's values; P10 must stay exactly Q2
$x = $live['Q3']; $x['P12'] = [ $st( 'Q9' ) ];
if ( $b = $c->check( 'Q3', $x, $sup ) ) { $fail( "WRONG Q3 P12 subset: $b[0]" ); }
$x = $live['Q3']; unset( $x['P10'] );
if ( !$c->check( 'Q3', $x, $sup ) ) { $fail( 'MISSED Q3 without P10' ); }
// exact values, partial repair: Q4 with P11 = Q2, Q5 (Q3 missing, Q5 extra) may drop Q5, but may not drop Q2 or add Q9
$nv4 = static fn ( array $after, array $before ) => RuleChecker::newViolations( $c->violations( 'Q4', $after, $sup ), $c->violations( 'Q4', $before, $sup ) );
$b4 = $live['Q4']; $b4['P11'] = [ $st( 'Q2' ), $st( 'Q5' ) ];
$a4 = $live['Q4']; $a4['P11'] = [ $st( 'Q2' ) ];
if ( $b = $nv4( $a4, $b4 ) ) { $fail( "WRONG removal of an extra exact value: $b[0]" ); }
$a4['P11'] = [ $st( 'Q5' ) ];
if ( !$nv4( $a4, $b4 ) ) { $fail( 'MISSED a newly missing exact value' ); }
$a4['P11'] = [ $st( 'Q2' ), $st( 'Q5' ), $st( 'Q9' ) ];
if ( !$nv4( $a4, $b4 ) ) { $fail( 'MISSED a second extra exact value' ); }
// a religious name only on a person
if ( !$c->check( '', [ 'P1' => [ $st( 'Q7537' ) ], 'P78' => [ $st( 'x' ) ] ], $sup ) ) { $fail( 'MISSED P78 on a non-person' ); }
// transitive classes, with two invented classes: QS a subclass of sacrament (closed), QP a subclass of person
$sup2 = static fn ( string $id ): array => [ 'QS' => [ 'Q81' ], 'QP' => [ 'Q32' ] ][$id] ?? $sup( $id );
if ( !$c->check( '', [ 'P1' => [ $st( 'QS' ) ] ], $sup2 ) ) { $fail( 'MISSED instance of a subclass of a closed class' ); }
if ( $b = $c->check( '', [ 'P1' => [ $st( 'QP' ) ], 'P78' => [ $st( 'x' ) ] ], $sup2 ) ) { $fail( "WRONG P78 on an instance of a subclass of person: $b[0]" ); }
if ( !$c->check( 'QS', [ 'P2' => [ $st( 'QT' ) ] ], static fn ( $id ) => $id === 'QT' ? [ 'QS' ] : [] ) ) { $fail( 'MISSED subclass cycle through another class' ); }
// qualifiers: P77 qualifies each P76 exactly once, with Q7942 or Q7943
$p76 = static fn ( array $q ) => [ 'P1' => [ $st( 'Q32' ) ], 'P76' => [ $st( 'a/b', $q ) ] ];
if ( $b = $c->check( '', $p76( [ 'P77' => [ 'Q7942' ] ] ), $sup ) ) { $fail( "WRONG P77 text: $b[0]" ); }
foreach ( [ 'none' => [], 'two' => [ 'P77' => [ 'Q7942', 'Q7943' ] ], 'wrong value' => [ 'P77' => [ 'Q5' ] ] ] as $k => $q ) {
	if ( !$c->check( '', $p76( $q ), $sup ) ) { $fail( "MISSED P77 $k" ); }
}
if ( !$c->check( '', [ 'P71' => [ $st( 'mr:x', [ 'P77' => [ 'Q7942' ] ] ) ] ], $sup ) ) { $fail( 'MISSED P77 on P71' ); }
// repairs: an edit may fix part of what was already broken, but not break more
$q76 = static fn ( array $q ) => [ 'P1' => [ $st( 'Q32' ) ], 'P76' => [ $st( 'a/b', [ 'P77' => $q ] ) ] ];
$nv = static fn ( array $after, array $before ) => RuleChecker::newViolations( $c->violations( 'Q1', $after, $sup ), $c->violations( 'Q1', $before, $sup ) );
if ( $b = $nv( $q76( [ 'Q7942', 'Q7943' ] ), $q76( [ 'Q7942', 'Q7943', 'Q5' ] ) ) ) { $fail( "WRONG partial qualifier repair: $b[0]" ); }
if ( !$nv( $q76( [ 'Q7942', 'Q7943', 'Q5' ] ), $q76( [ 'Q7942', 'Q7943' ] ) ) ) { $fail( 'MISSED a qualifier added to a broken statement' ); }
if ( !$nv( $q76( [ 'Q7942', 'Q7943' ] ), $q76( [] ) ) ) { $fail( 'MISSED two qualifiers where there were none' ); }
if ( !$nv( $q76( [ 'Q5' ] ), $q76( [ 'Q6' ] ) ) ) { $fail( 'MISSED a different wrong qualifier' ); }
$q33 = static fn ( array $p1 ) => [ 'P1' => array_map( $st, $p1 ) ];
$nv33 = static fn ( array $after, array $before ) => RuleChecker::newViolations( $c->violations( 'Q33', $after, $sup ), $c->violations( 'Q33', $before, $sup ) );
if ( $b = $nv33( $q33( [ 'Q32' ] ), $q33( [ 'Q32', 'Q6' ] ) ) ) { $fail( "WRONG partial repair of a forbidden class: $b[0]" ); }
if ( !$nv33( $q33( [ 'Q32', 'Q6' ] ), $q33( [ 'Q32' ] ) ) ) { $fail( 'MISSED a second forbidden class' ); }
// dependents: removing a class's P2 must not leave its instances breaking a rule (CodeRabbit's example, invented IDs)
$G = [ 'Q9000' => [ 'P2' => [ $st( 'Q194' ) ] ], 'Q9001' => [ 'P1' => [ $st( 'Q9000' ) ], 'P48' => [ $st( 'Q5' ) ] ],
	'Q9002' => [ 'P2' => [ $st( 'Q9000' ) ] ], 'Q9003' => [ 'P1' => [ $st( 'Q9002' ) ], 'P48' => [ $st( 'Q5' ) ] ] ];
$links = static function ( string $x ) use ( $G ): array {
	return array_keys( array_filter( $G, static fn ( $st ) => in_array( $x, array_column( array_merge( ...array_values( $st ) ), 'v' ), true ) ) );
};
$of = static fn ( string $x ) => $G[$x] ?? $live[$x] ?? null;
$gsup = static fn ( string $x ): array => array_column( ( $G[$x] ?? $live[$x] ?? [] )['P2'] ?? [], 'v' );
if ( $b = $c->check( 'Q9001', $G['Q9001'], $gsup ) ) { $fail( "WRONG instance of a subclass of Q194 with P48: $b[0]" ); }
$d = $c->dependentViolations( 'Q9000', [ 'Q194' ], [], $links, $of, $gsup );
if ( count( $d ) !== 2 ) { $fail( 'MISSED dependents of a removed P2: ' . json_encode( $d ) ); }
if ( $b = $c->dependentViolations( 'Q9000', [ 'Q194' ], [ 'Q194', 'Q81' ], $links, $of, $gsup ) ) {
	if ( array_filter( $b, static fn ( $m ) => str_contains( $m, 'P48' ) ) ) { $fail( "WRONG P48 after adding a P2: $b[0]" ); }
}
if ( $c->dependentViolations( 'Q9000', [ 'Q194' ], [ 'Q194' ], $links, $of, $gsup ) ) { $fail( 'WRONG dependents when P2 is unchanged' ); }
$d = $c->dependentViolations( 'Q9000', [ 'Q194' ], [], $links, $of, $gsup, 1 );
if ( $d !== [ 'Q9000: this change of P2 reaches more than 1 items, too many to check in one save' ] ) { $fail( 'MISSED the limit on dependents: ' . json_encode( $d ) ); }
// a dependent that stays valid: the limit alone refuses the edit
$G2 = [ 'Q9000' => [ 'P2' => [ $st( 'Q194' ) ] ], 'Q9002' => [ 'P2' => [ $st( 'Q9000' ) ] ], 'Q9004' => [ 'P2' => [ $st( 'Q9000' ) ] ] ];
$links2 = static fn ( string $x ): array => array_keys( array_filter( $G2, static fn ( $e ) => in_array( $x, array_column( $e['P2'] ?? [], 'v' ), true ) ) );
$of2 = static fn ( string $x ) => $G2[$x] ?? $live[$x] ?? null;
$gsup2 = static fn ( string $x ): array => array_column( ( $G2[$x] ?? $live[$x] ?? [] )['P2'] ?? [], 'v' );
if ( $d = $c->dependentViolations( 'Q9000', [ 'Q194' ], [], $links2, $of2, $gsup2 ) ) { $fail( 'WRONG valid dependents: ' . json_encode( $d ) ); }
if ( count( $c->dependentViolations( 'Q9000', [ 'Q194' ], [], $links2, $of2, $gsup2, 1 ) ) !== 1 ) { $fail( 'MISSED the limit with valid dependents' ); }
// entities that only use the class as a value are not dependents, but loading them counts toward the limit; the lookup is told the most it may return
$G3 = $G2 + [ 'Q9005' => [ 'P48' => [ $st( 'Q9000' ) ] ] ];
$asked = [];
$links3 = static function ( string $x, int $max ) use ( $G3, &$asked ): array {
	$asked[] = $max;
	return array_keys( array_filter( $G3, static fn ( $e ) => in_array( $x, array_column( array_merge( ...array_values( $e ) ), 'v' ), true ) ) );
};
$of3 = static fn ( string $x ) => $G3[$x] ?? $live[$x] ?? null;
if ( $d = $c->dependentViolations( 'Q9000', [ 'Q194' ], [], $links3, $of3, $gsup2, 3 ) ) { $fail( 'WRONG valid dependents with a non-dependent linker: ' . json_encode( $d ) ); }
if ( ( $asked[0] ?? null ) !== 4 ) { $fail( 'WRONG most links asked for: ' . json_encode( $asked ) ); }
if ( count( $c->dependentViolations( 'Q9000', [ 'Q194' ], [], $links3, $of3, $gsup2, 2 ) ) !== 1 ) { $fail( 'MISSED a non-dependent linker counting toward the limit' ); }
// removals
$x = $live['Q54']; unset( $x['P1'] );
if ( !$c->check( 'Q54', $x, $sup ) ) { $fail( 'MISSED removal' ); }
if ( !$c->check( 'Q3', [], $sup ) ) { $fail( 'MISSED blanking' ); }
echo count( $live ), ' live entities, ', count( $no ), " refused cases, $n failures\n";
exit( (int)( $n > 0 ) );
