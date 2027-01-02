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
	['','P78','x'],['Q1093','P81','Q7945'],['','P77','Q7942'],['Q7536','P2','Q7537'],['Q924','P1','Q32'],['Q1','P83','x'] ];
// an item outside the closed set of 21 is refused as Q84 even with a COECDR ID: the closed class, not P83, refuses it
foreach ( [ '', 'Q79' ] as $i ) {
	$x = $with( $i, 'P1', $st( 'Q84' ) ); $x['P83'][] = $st( 'oec:test' );
	$b = $c->check( $i, $x, $sup );
	if ( !$b || !preg_grep( '/closed|Q84/', $b ) ) {
		$fail( "MISSED closed class $i: " . json_encode( $b ) );
	}
}
foreach ( $no as [$i, $p, $v] ) {
	if ( !$add( $i, $p, $v ) ) {
		$fail( "MISSED $i $p $v" );
	}
}
// each must pass
foreach ( [ ['','P1','Q32'],['','P1','Q83'],['','P1','Q166'],['Q61','P24','Q48'],['Q161','P44','Q93'] ] as [$i, $p, $v] ) {
	if ( $b = $add( $i, $p, $v ) ) {
		$fail( "WRONG $i $p $v: $b[0]" );
	}
}
// an ecumenical council must keep its COECDR ID (P83)
$x = $live['Q23']; unset( $x['P83'] );
if ( !$c->check( 'Q23', $x, $sup ) ) { $fail( 'MISSED Q23 without P83' ); }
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
if ( $b = $c->check( '', $p76( [ 'P77' => [ 'Q7942' ], 'P82' => [ 'Q7955' ] ] ), $sup ) ) { $fail( "WRONG P77 text: $b[0]" ); }
foreach ( [ 'none' => [], 'two' => [ 'P77' => [ 'Q7942', 'Q7943' ] ], 'wrong value' => [ 'P77' => [ 'Q5' ] ] ] as $k => $q ) {
	if ( !$c->check( '', $p76( $q + [ 'P82' => [ 'Q7955' ] ] ), $sup ) ) { $fail( "MISSED P77 $k" ); }
}
// P82 «ruolo nell'elogio»: each P76 has exactly one role, commemorated (Q7955) or mentioned (Q7956)
if ( $b = $c->check( '', $p76( [ 'P77' => [ 'Q7943' ], 'P82' => [ 'Q7956' ] ] ), $sup ) ) { $fail( "WRONG P82 mentioned: $b[0]" ); }
foreach ( [ 'none' => [], 'two' => [ 'Q7955', 'Q7956' ], 'wrong value' => [ 'Q7942' ] ] as $k => $r ) {
	if ( !$c->check( '', $p76( [ 'P77' => [ 'Q7942' ] ] + ( $r ? [ 'P82' => $r ] : [] ) ), $sup ) ) { $fail( "MISSED P82 $k" ); }
}
if ( !$c->check( '', [ 'P71' => [ $st( 'mr:x', [ 'P82' => [ 'Q7955' ] ] ) ] ], $sup ) ) { $fail( 'MISSED P82 on P71' ); }
if ( !$c->check( '', [ 'P71' => [ $st( 'mr:x', [ 'P77' => [ 'Q7942' ] ] ) ] ], $sup ) ) { $fail( 'MISSED P77 on P71' ); }
// P84 «testo come stampato»: any monolingual text on P76, in la or it only
$mt = static fn ( string $t, string $l ) => json_encode( [ 'text' => $t, 'language' => $l ] );
$ok84 = [ 'P77' => [ 'Q7942' ], 'P82' => [ 'Q7955' ] ];
if ( $b = $c->check( '', $p76( $ok84 + [ 'P84' => [ $mt( 'Petri (Lauréntii) X', 'la' ), $mt( 'Pietro (Lorenzo) X', 'it' ) ] ] ), $sup ) ) { $fail( "WRONG P84 la and it: $b[0]" ); }
if ( !$c->check( '', $p76( $ok84 + [ 'P84' => [ $mt( 'Peter X', 'en' ) ] ] ), $sup ) ) { $fail( 'MISSED P84 in en' ); }
foreach ( [ 'somevalue', 'novalue' ] as $t ) {
	if ( !$c->check( '', $p76( $ok84 + [ 'P84' => [ $t ] ] ), $sup ) ) { $fail( "MISSED P84 $t" ); }
}
if ( !$c->check( '', [ 'P71' => [ $st( 'mr:x', [ 'P84' => [ $mt( 'X', 'la' ) ] ] ) ] ], $sup ) ) { $fail( 'MISSED P84 on P71' ); }
if ( !$c->check( '', [ 'P84' => [ $st( $mt( 'X', 'la' ) ) ] ], $sup ) ) { $fail( 'MISSED P84 main statement' ); }
// repairs: an edit may fix part of what was already broken, but not break more
$q76 = static fn ( array $q ) => [ 'P1' => [ $st( 'Q32' ) ], 'P76' => [ $st( 'a/b', [ 'P77' => $q ] ) ] ];
$nv = static fn ( array $after, array $before ) => RuleChecker::newViolations( $c->violations( 'Q1', $after, $sup ), $c->violations( 'Q1', $before, $sup ) );
if ( $b = $nv( $q76( [ 'Q7942', 'Q7943' ] ), $q76( [ 'Q7942', 'Q7943', 'Q5' ] ) ) ) { $fail( "WRONG partial qualifier repair: $b[0]" ); }
if ( !$nv( $q76( [ 'Q7942', 'Q7943', 'Q5' ] ), $q76( [ 'Q7942', 'Q7943' ] ) ) ) { $fail( 'MISSED a qualifier added to a broken statement' ); }
$e84 = static fn ( array $t ) => [ 'P1' => [ $st( 'Q32' ) ], 'P76' => [ $st( 'a/b', $ok84 + [ 'P84' => array_map( static fn ( $x ) => $mt( $x, 'en' ), $t ) ] ) ] ];
if ( !$nv( $e84( [ 'Peter', 'Paul' ] ), $e84( [ 'Peter' ] ) ) ) { $fail( 'MISSED a second en P84 added beside one' ); }
if ( $b = $nv( $e84( [ 'Peter' ] ), $e84( [ 'Peter', 'Paul' ] ) ) ) { $fail( "WRONG partial P84 repair: $b[0]" ); }
if ( $b = $nv( $e84( [ 'Peter' ] ), $e84( [ 'Peter' ] ) ) ) { $fail( "WRONG unchanged en P84: $b[0]" ); }
if ( !$nv( $q76( [ 'Q7942', 'Q7943' ] ), $q76( [] ) ) ) { $fail( 'MISSED two qualifiers where there were none' ); }
if ( !$nv( $q76( [ 'Q5' ] ), $q76( [ 'Q6' ] ) ) ) { $fail( 'MISSED a different wrong qualifier' ); }
$q33 = static fn ( array $p1 ) => [ 'P1' => array_map( $st, $p1 ) ];
$nv33 = static fn ( array $after, array $before ) => RuleChecker::newViolations( $c->violations( 'Q33', $after, $sup ), $c->violations( 'Q33', $before, $sup ) );
if ( $b = $nv33( $q33( [ 'Q32' ] ), $q33( [ 'Q32', 'Q6' ] ) ) ) { $fail( "WRONG partial repair of a forbidden class: $b[0]" ); }
if ( !$nv33( $q33( [ 'Q32', 'Q6' ] ), $q33( [ 'Q32' ] ) ) ) { $fail( 'MISSED a second forbidden class' ); }
// dependents: removing a class's P2 must not leave its instances breaking a rule (invented IDs Q9000 and up). $dep edits
// Q9000's P2 from Q194 to $newP2 in graph $g; its lookup honours $max, lists the entities linking to a class in the
// graph's order, and puts $junk[class] rows of pages that are not entities first.
$dep = static function ( array $g, int $limit = 2000, array $newP2 = [], array $junk = [], ?array &$asked = null, array $oldP2 = [ 'Q194' ] ) use ( $c, $live ): array {
	$links = static function ( string $x, int $max ) use ( $g, $junk, &$asked ): array {
		$asked[] = $max;
		$all = array_merge( array_fill( 0, $junk[$x] ?? 0, null ), array_keys( array_filter( $g,
			static fn ( $e ) => in_array( $x, array_column( array_merge( ...array_values( $e ) ), 'v' ), true ) ) ) );
		$got = array_slice( $all, 0, max( 0, $max ) );
		return [ 'ids' => array_values( array_filter( $got ) ), 'rows' => count( $got ), 'complete' => count( $all ) <= $max ];
	};
	$of = static fn ( string $x ) => $g[$x] ?? $live[$x] ?? null;
	$sup = static fn ( string $x ): array => array_column( ( $g[$x] ?? $live[$x] ?? [] )['P2'] ?? [], 'v' );
	return $c->dependentViolations( 'Q9000', $oldP2, $newP2, $links, $of, $sup, $limit );
};
$tooMany = static fn ( int $n ) => [ "Q9000: this change of P2 reaches more than $n links, too many to check in one save" ];
$about = static fn ( array $d, string $x ) => (bool)array_filter( $d, static fn ( $m ) => str_starts_with( $m, "$x:" ) );
$E = [ 'Q9000' => [ 'P2' => [ $st( 'Q194' ) ] ] ];
$G = $E + [ 'Q9001' => [ 'P1' => [ $st( 'Q9000' ) ], 'P48' => [ $st( 'Q5' ) ] ],
	'Q9002' => [ 'P2' => [ $st( 'Q9000' ) ] ], 'Q9003' => [ 'P1' => [ $st( 'Q9002' ) ], 'P48' => [ $st( 'Q5' ) ] ] ];
$gsup = static fn ( string $x ): array => array_column( ( $G[$x] ?? $live[$x] ?? [] )['P2'] ?? [], 'v' );
if ( $b = $c->check( 'Q9001', $G['Q9001'], $gsup ) ) { $fail( "WRONG instance of a subclass of Q194 with P48: $b[0]" ); }
$d = $dep( $G );
if ( count( $d ) !== 2 || !$about( $d, 'Q9001' ) || !$about( $d, 'Q9003' ) ) { $fail( 'MISSED dependents of a removed P2: ' . json_encode( $d ) ); }
if ( array_filter( $dep( $G, 2000, [ 'Q194', 'Q81' ] ), static fn ( $m ) => str_contains( $m, 'P48' ) ) ) { $fail( 'WRONG P48 after adding a P2' ); }
if ( $d = $dep( $G, 2000, [ 'Q194' ] ) ) { $fail( 'WRONG dependents when P2 is unchanged: ' . json_encode( $d ) ); }
if ( ( $d = $dep( $G, 1 ) ) !== $tooMany( 1 ) ) { $fail( 'MISSED the limit on dependents: ' . json_encode( $d ) ); }
// dependents that stay valid: only the limit refuses; the lookup is asked for what is left of the budget
$G2 = $E + [ 'Q9002' => [ 'P2' => [ $st( 'Q9000' ) ] ], 'Q9004' => [ 'P2' => [ $st( 'Q9000' ) ] ] ];
$asked = [];
if ( $d = $dep( $G2, 2000, [], [], $asked ) ) { $fail( 'WRONG valid dependents: ' . json_encode( $d ) ); }
if ( $asked !== [ 2000, 1998, 1998 ] ) { $fail( 'WRONG budget asked for: ' . json_encode( $asked ) ); }
if ( $dep( $G2, 1 ) !== $tooMany( 1 ) ) { $fail( 'MISSED the limit with valid dependents' ); }
// an entity that only uses the class as a value is no dependent, but its row counts
$G3 = $G2 + [ 'Q9005' => [ 'P48' => [ $st( 'Q9000' ) ] ] ];
if ( $d = $dep( $G3, 3 ) ) { $fail( 'WRONG valid dependents with a non-dependent linker: ' . json_encode( $d ) ); }
if ( $dep( $G3, 2 ) !== $tooMany( 2 ) ) { $fail( 'MISSED a non-dependent linker counting toward the limit' ); }
// pages that are not entities, ahead of an invalid dependent, count too: a full page of them is no complete scan
if ( $dep( $G, 5, [], [ 'Q9000' => 5 ] ) !== $tooMany( 5 ) ) { $fail( 'MISSED non-entity rows filling the budget' ); }
if ( count( $dep( $G, 2000, [], [ 'Q9000' => 5 ] ) ) !== 2 ) { $fail( 'MISSED dependents after non-entity rows' ); }
// an entity met again is not checked again, but it still takes a row: Q9003 is a subclass of Q9000 and of Q9002, and
// Q9004 an invalid instance of Q9002 listed after it. Every limit must find Q9004 or refuse.
$G4 = $E + [ 'Q9002' => [ 'P2' => [ $st( 'Q9000' ) ] ], 'Q9003' => [ 'P2' => [ $st( 'Q9000' ), $st( 'Q9002' ) ] ],
	'Q9004' => [ 'P1' => [ $st( 'Q9002' ) ], 'P48' => [ $st( 'Q5' ) ] ] ];
for ( $lim = 0; $lim <= 6; $lim++ ) {
	$d = $dep( $G4, $lim );
	if ( $d !== $tooMany( $lim ) && !$about( $d, 'Q9004' ) ) { $fail( "MISSED Q9004 behind a seen row, limit $lim: " . json_encode( $d ) ); }
}
if ( !$about( $dep( $G4 ), 'Q9004' ) ) { $fail( 'MISSED Q9004 behind a seen row' ); }
$asked = [];
$dep( $G4, 2000, [], [], $asked );
if ( $asked !== [ 2000, 1998, 1996 ] ) { $fail( 'WRONG rows counted with seen entities: ' . json_encode( $asked ) ); }
// first met as a mere linker, later as an instance: Q9001 uses Q9000 as a value before it is found as an instance of Q9002
$G5 = $E + [ 'Q9001' => [ 'P1' => [ $st( 'Q9002' ) ], 'P48' => [ $st( 'Q9000' ) ] ], 'Q9002' => [ 'P2' => [ $st( 'Q9000' ) ] ] ];
if ( !$about( $dep( $G5 ), 'Q9001' ) ) { $fail( 'MISSED an instance first met as a linker' ); }
// first met as an instance, later as a subclass: Q9010 is an instance of Q9000 and a subclass of Q9011, itself a subclass of
// Q9000; Q9012, an instance of Q9010, must be checked
$G6 = $E + [ 'Q9010' => [ 'P1' => [ $st( 'Q9000' ) ], 'P2' => [ $st( 'Q9011' ) ] ], 'Q9011' => [ 'P2' => [ $st( 'Q9000' ) ] ],
	'Q9012' => [ 'P1' => [ $st( 'Q9010' ) ], 'P48' => [ $st( 'Q5' ) ] ] ];
if ( !$about( $dep( $G6 ), 'Q9012' ) ) { $fail( 'MISSED the instances of a subclass first met as an instance' ); }
// a P2 change that gains or loses no class a rule names cannot change a dependent: no lookup at all, whatever the links.
// «santo» (Q7536) is used as a value by thousands of items: giving it an invented superclass Q9020 must pass at limit 0
$noLinks = static function ( string $x, int $max ) use ( $fail ): array { $fail( "WRONG lookup of $x" ); return [ 'ids' => [], 'rows' => 0, 'complete' => true ]; };
$liveOf = static fn ( string $x ) => $live[$x] ?? null;
if ( $d = $c->dependentViolations( 'Q7536', [], [ 'Q9020' ], $noLinks, $liveOf, $sup, 0 ) ) { $fail( 'WRONG scan of an unruled P2 change: ' . json_encode( $d ) ); }
// the dependent cases above gain or lose Q194, which a rule names, so they are scanned; and the rule classes are collected
$ruled = ( new ReflectionMethod( $c, 'ruleClasses' ) )->invoke( $c );
if ( !in_array( 'Q32', $ruled, true ) || !in_array( 'Q87', $ruled, true ) ) { $fail( 'MISSED rule classes: ' . json_encode( $ruled ) ); }
// widening a cycle that is already there: Q9000 is its own subclass, Q9001 a subclass of Q9000; making Q9001 a superclass of
// Q9000 too puts Q9001 in a cycle, though no class a rule names is gained
$G7 = [ 'Q9000' => [ 'P2' => [ $st( 'Q9000' ) ] ], 'Q9001' => [ 'P2' => [ $st( 'Q9000' ) ] ] ];
$asked = [];
if ( !$about( $dep( $G7, 2000, [ 'Q9000', 'Q9001' ], [], $asked, [ 'Q9000' ] ), 'Q9001' ) ) { $fail( 'MISSED a dependent brought into a cycle' ); }
// statements with the same value: each is its own, for the qualifier count and for wrong qualifier values. $says: some
// message among $res contains $part
$says = static fn ( array $res, string $part ): bool => (bool)array_filter( $res, static fn ( $m ) => str_contains( $m, $part ) );
$p76 = static fn ( array ...$qs ) => [ 'P1' => [ $st( 'Q32' ) ], 'P76' => array_map(
	static fn ( $q, $i ) => [ 'v' => 'a/b', 'q' => [ 'P77' => $q ], 'id' => "Q1-$i" ], $qs, array_keys( $qs ) ) ];
if ( !$says( $nv( $p76( [ 'Q7942', 'Q7943' ], [ 'Q7942', 'Q7943' ] ), $p76( [ 'Q7942', 'Q7943' ], [ 'Q7942' ] ) ), 'needs exactly one P77' ) ) { $fail( 'MISSED a second P77 on a repeated P76' ); }
if ( !$says( $nv( $p76( [ 'Q5' ], [ 'Q5' ] ), $p76( [ 'Q5' ], [ 'Q7942' ] ) ), 'P77 on P76 may be only' ) ) { $fail( 'MISSED a wrong P77 on a repeated P76' ); }
if ( $b = $nv( $p76( [ 'Q7942' ], [ 'Q7942' ] ), $p76( [ 'Q7942', 'Q7943' ], [ 'Q7942' ] ) ) ) { $fail( "WRONG repair of a repeated P76: $b[0]" ); }
// a violation already there may not grow: one more wrong value, or one more misplaced statement, is new, and refused by the
// rule named in $rule (another rule's refusal would hide a gap); the unchanged violation, and a smaller one, pass
$grows = static function ( string $id, array $before, array $after, string $rule, string $what, ?array $smaller = null ) use ( $c, $sup, $fail, $says ): void {
	$nvx = static fn ( array $x, array $y ) => RuleChecker::newViolations( $c->violations( $id, $x, $sup ), $c->violations( $id, $y, $sup ) );
	if ( !$says( $nvx( $after, $before ), $rule ) ) { $fail( "MISSED a growing violation: $what" ); }
	if ( $b = $nvx( $before, $before ) ) { $fail( "WRONG unchanged violation: $what: $b[0]" ); }
	if ( $smaller !== null && ( $b = $nvx( $smaller, $before ) ) ) { $fail( "WRONG smaller violation: $what: $b[0]" ); }
};
$person = [ 'P1' => [ $st( 'Q32' ) ] ];
$p71 = static fn ( array ...$qs ) => $person + [ 'P71' => array_map( static fn ( $q, $i ) => [ 'v' => 'x', 'q' => $q, 'id' => "Q1-$i" ], $qs, array_keys( $qs ) ) ];
$grows( 'Q1', $p71( [ 'P77' => [ 'Q7942' ] ], [] ), $p71( [ 'P77' => [ 'Q7942' ] ], [ 'P77' => [ 'Q7942' ] ] ), 'P77 qualifies only', 'P77 on a second P71' );
$grows( 'Q1', $person + [ 'P77' => [ $st( 'Q7942' ) ] ], $person + [ 'P77' => [ $st( 'Q7942' ), $st( 'Q7943' ) ] ], 'P77 is a qualifier only', 'P77 as a second statement' );
$grows( 'Q2', array_merge( $live['Q2'], [ 'P5' => [ $st( 'Q5' ) ] ] ), array_merge( $live['Q2'], [ 'P5' => [ $st( 'Q5' ), $st( 'Q6' ) ] ] ), 'P5 may have only', 'a second wrong P5 value' );
$grows( '', [ 'P44' => [ $st( 'Q93' ) ] ], [ 'P44' => [ $st( 'Q93' ), $st( 'Q94' ) ] ], 'P44 may be used only on', 'a second P44 where it may not be used' );
$grows( 'Q109', array_merge( $live['Q109'], [ 'P41' => [ $st( 'Q5' ) ] ] ), array_merge( $live['Q109'], [ 'P41' => [ $st( 'Q5' ), $st( 'Q6' ) ] ] ), 'P41 may only have', 'a second wrong P41 on Q109' );
$grows( '', [ 'P49' => [ $st( 'a' ) ] ], [ 'P49' => [ $st( 'a' ), $st( 'b' ) ] ], 'P49 requires P48', 'a second P49 without P48' );
$grows( '', [ 'P43' => [ $st( 'a' ) ], 'P1' => [ $st( 'Q81' ) ] ], [ 'P43' => [ $st( 'a' ), $st( 'b' ) ], 'P1' => [ $st( 'Q81' ) ] ], 'P43 excludes instance of', 'a second P43 on a sacrament' );
$p1 = static fn ( string ...$cs ) => [ 'P1' => array_map( $st, $cs ) ];
$grows( '', $p1( 'Q5', 'Q5' ), $p1( 'Q5', 'Q5', 'Q6', 'Q6' ), 'the same class twice (Q6', 'a second class twice' );
$grows( '', $p1( 'Q5', 'Q5' ), $p1( 'Q5', 'Q5', 'Q5' ), 'the same class twice (Q5', 'a class a third time' );
$grows( '', $p1( 'Q5', 'Q5', 'Q5', 'Q6', 'Q6' ), $p1( 'Q5', 'Q5', 'Q6', 'Q6', 'Q6' ), 'the same class twice (Q6', 'one class fewer, another more', $p1( 'Q5', 'Q5', 'Q6', 'Q6' ) );
// statement IDs come from the entity's JSON
if ( ( RuleChecker::statementsFromJson( [ 'P5' => [ [ 'id' => 'Q1$x', 'mainsnak' => [ 'snaktype' => 'novalue' ] ] ] ] )['P5'][0]['id'] ?? null ) !== 'Q1$x' ) { $fail( 'MISSED the statement ID from JSON' ); }
// removals
$x = $live['Q54']; unset( $x['P1'] );
if ( !$c->check( 'Q54', $x, $sup ) ) { $fail( 'MISSED removal' ); }
if ( !$c->check( 'Q3', [], $sup ) ) { $fail( 'MISSED blanking' ); }
echo count( $live ), ' live entities, ', count( $no ), " refused cases, $n failures\n";
exit( (int)( $n > 0 ) );
