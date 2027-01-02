<?php
namespace OntologyRules;

/**
 * Checks one entity's statements against rules.json, as check_rules.py does for the whole repository.
 * No MediaWiki dependency.
 *
 * Statements are given as property ID => list of [ 'v' => value, 'q' => [ qualifier property ID => values ], 'id' => the
 * statement's GUID, if it has one ],
 * deprecated statements left out. A value is an entity ID, a string, or the snak type ('somevalue', 'novalue').
 *
 * Classes are transitive over P2 (subclass of), as in check_rules.py: a rule on a class also applies to the instances
 * of its subclasses. The superclasses of other entities come from a callable, string $id => string[] (its P2 values).
 *
 * Not checked here: max_subjects, which needs a count over the whole repository (check_rules.py checks it).
 */
class RuleChecker {
	private array $rules;

	public function __construct( array $rules ) {
		$this->rules = $rules + [ 'closed_classes' => [], 'no_subclass_of' => [], 'closed_parts' => [], 'class_requires' => [],
			'property_requires_class' => [], 'property_requires_property' => [], 'property_excludes_class' => [],
			'only_properties' => [], 'forbidden' => [], 'property_subjects' => [], 'property_values' => [],
			'exact_values' => [], 'qualifiers' => [] ];
	}

	public static function fromFile( string $file ): self {
		return new self( json_decode( file_get_contents( $file ), true, 64, JSON_THROW_ON_ERROR ) );
	}

	/**
	 * Statements from the "claims" of an entity's JSON, as the API and dumps give them.
	 * @return array<string,list<array{v:string,q:array<string,string[]>}>>
	 */
	public static function statementsFromJson( array $claims ): array {
		$value = static function ( array $snak ): string {
			if ( ( $snak['snaktype'] ?? 'value' ) !== 'value' ) {
				return $snak['snaktype'];
			}
			$v = $snak['datavalue']['value'] ?? null;
			return is_array( $v ) && isset( $v['id'] ) ? $v['id'] : ( is_string( $v ) ? $v : json_encode( $v ) );
		};
		$out = [];
		foreach ( $claims as $p => $list ) {
			foreach ( $list as $s ) {
				if ( ( $s['rank'] ?? 'normal' ) === 'deprecated' ) {
					continue;
				}
				$q = [];
				foreach ( $s['qualifiers'] ?? [] as $qp => $snaks ) {
					$q[$qp] = array_map( $value, $snaks );
				}
				$out[$p][] = [ 'v' => $value( $s['mainsnak'] ), 'q' => $q, 'id' => $s['id'] ?? null ];
			}
		}
		return $out;
	}

	/**
	 * The messages of the violations in $new that were not already in $old: a violation counts as already there when $old has
	 * one with the same key whose offending values include all of the new ones, and whose count is on the same side of the
	 * rule and no closer to it. So an edit may repair part of what was broken, but not break more.
	 * @param list<array{key:string,msg:string,vals:string[],count:?int}> $new
	 * @param list<array{key:string,msg:string,vals:string[],count:?int}> $old
	 * @return string[]
	 */
	public static function newViolations( array $new, array $old ): array {
		$out = [];
		foreach ( $new as $v ) {
			$known = false;
			foreach ( $old as $o ) {
				if ( $o['key'] === $v['key'] && !array_diff( $v['vals'], $o['vals'] )
					&& ( $v['count'] === null || ( $o['count'] !== null && $v['count'] * $o['count'] > 0 && abs( $v['count'] ) <= abs( $o['count'] ) ) )
				) {
					$known = true;
					break;
				}
			}
			if ( !$known ) {
				$out[] = $v['msg'];
			}
		}
		return array_values( array_unique( $out ) );
	}

	/**
	 * When an edit changes the P2 of $id, the entities whose classes it reaches (its instances and subclasses, and theirs,
	 * all the way down) may break rules that the edit itself does not: only an entity's own classes matter to the rules,
	 * so these are all it can affect. This rechecks them with the P2 of $id before and after the edit, and returns what
	 * the edit newly breaks in them. If they cannot all be found within $limit backlink rows, the edit is refused.
	 * @param callable $linksTo (string $id, int $max) => array{ids:string[],rows:int,complete:bool}: the entities among the
	 *   first $max pages that link to $id, how many rows were read for them (pages that are not entities included), and
	 *   whether those were all the links there are
	 * @param callable $statementsOf string $id => statements, as check() takes them; null if there is no such entity
	 * @param callable $superclasses string $id => string[]: P2 values as they are before the edit
	 * @param int $limit how many backlink rows may be read in all, across every class reached
	 * @return string[]
	 */
	public function dependentViolations( string $id, array $oldP2, array $newP2, callable $linksTo, callable $statementsOf,
		callable $superclasses, int $limit = 2000
	): array {
		sort( $oldP2 );
		sort( $newP2 );
		if ( $oldP2 === $newP2 ) {
			return [];
		}
		$before = static fn ( string $x ): array => $x === $id ? $oldP2 : $superclasses( $x );
		$after = static fn ( string $x ): array => $x === $id ? $newP2 : $superclasses( $x );
		// a dependent's classes change only by the ancestors that $id gains or loses, and the rules look at classes only
		// through the classes they name: if none of those is gained or lost, no dependent can change, and nothing need
		// be looked up.
		$ancestors = static function ( callable $up ) use ( $id ): array {
			$seen = [];
			$stack = [ $id ];
			while ( $stack ) {
				foreach ( $up( array_pop( $stack ) ) as $z ) {
					if ( !isset( $seen[$z] ) ) {
						$seen[$z] = true;
						$stack[] = $z;
					}
				}
			}
			return array_keys( $seen );
		};
		$a0 = $ancestors( $before );
		$a1 = $ancestors( $after );
		// a dependent comes into a cycle only through $id, so a cycle after the edit is always scanned
		if ( !in_array( $id, $a1, true )
			&& !array_intersect( array_merge( array_diff( $a0, $a1 ), array_diff( $a1, $a0 ) ), $this->ruleClasses() )
		) {
			return [];
		}
		$tooMany = [ "$id: this change of P2 reaches more than $limit links, too many to check in one save" ];
		$out = [];
		// an entity can link to a class before it turns out to be its instance or subclass, and can be reached through
		// several classes: its statements are loaded once, and checking it and walking its subclasses are kept apart
		$loaded = [];
		$checked = [];
		$queued = [ $id => true ];
		$queue = [ $id ];
		$rows = 0;
		while ( $queue ) {
			$c = array_shift( $queue );
			$r = $linksTo( $c, $limit - $rows );
			$rows += $r['rows'];
			if ( !$r['complete'] || $rows > $limit ) {
				return $tooMany;
			}
			foreach ( $r['ids'] as $y ) {
				if ( $y === $id ) {
					continue;
				}
				if ( !array_key_exists( $y, $loaded ) ) {
					$loaded[$y] = $statementsOf( $y );
				}
				$st = $loaded[$y];
				if ( $st === null ) {
					continue;
				}
				$p1 = array_column( $st['P1'] ?? [], 'v' );
				$p2 = array_column( $st['P2'] ?? [], 'v' );
				if ( !in_array( $c, $p1, true ) && !in_array( $c, $p2, true ) ) {
					continue;
				}
				if ( !isset( $checked[$y] ) ) {
					$checked[$y] = true;
					$out = array_merge( $out, self::newViolations( $this->violations( $y, $st, $after ), $this->violations( $y, $st, $before ) ) );
				}
				if ( in_array( $c, $p2, true ) && !isset( $queued[$y] ) ) {
					$queued[$y] = true;
					$queue[] = $y;
				}
			}
		}
		return array_values( array_unique( $out ) );
	}

	/** The classes that some rule names, the only ones whose membership the rules look at. @return string[] */
	private function ruleClasses(): array {
		$r = $this->rules;
		$out = array_merge( array_column( $r['closed_classes'], 'class' ), array_column( $r['property_excludes_class'], 'class' ) );
		foreach ( array_merge( $r['class_requires'], $r['property_requires_class'] ) as $x ) {
			$out = array_merge( $out, $x['classes'] );
		}
		foreach ( $r['forbidden'] as $f ) {
			if ( in_array( 'P1', (array)$f['property'], true ) ) {
				$out = array_merge( $out, $f['not'] ?? [] );
			}
		}
		return array_values( array_unique( $out ) );
	}

	/**
	 * @param string $id the entity's ID, or '' for a new entity
	 * @param array<string,list<array{v:string,q:array<string,string[]>}>> $statements
	 * @param callable|null $superclasses string $id => string[]: the P2 values of another entity
	 * @return string[] the rules that are broken
	 */
	public function check( string $id, array $statements, ?callable $superclasses = null ): array {
		return array_values( array_unique( array_column( $this->violations( $id, $statements, $superclasses ), 'msg' ) ) );
	}

	/**
	 * The broken rules, each with a key that stays the same while the violation is the same, so that an edit can be
	 * compared with the state before it (newViolations()): 'vals' are the offending values, 'count' how far a count is
	 * from what the rule wants.
	 * @return list<array{key:string,msg:string,vals:string[],count:?int}>
	 */
	public function violations( string $id, array $statements, ?callable $superclasses = null ): array {
		$out = [];
		$add = static function ( string $msg, ?string $key = null, array $vals = [], ?int $count = null ) use ( &$out ): void {
			$out[] = [ 'key' => $key ?? $msg, 'msg' => $msg, 'vals' => array_values( array_unique( $vals ) ), 'count' => $count ];
		};

		$name = $id === '' ? 'new item' : $id;
		$get = static fn ( string $p ): array => array_column( $statements[$p] ?? [], 'v' );
		$up = function ( string $x ) use ( $id, $get, $superclasses ): array {
			if ( $x === $id && $id !== '' ) {
				return $get( 'P2' );
			}
			return $superclasses ? $superclasses( $x ) : [];
		};
		$anc = static function ( string $x ) use ( $up ): array {
			$seen = [];
			$stack = [ $x ];
			while ( $stack ) {
				foreach ( $up( array_pop( $stack ) ) as $z ) {
					if ( !isset( $seen[$z] ) ) {
						$seen[$z] = true;
						$stack[] = $z;
					}
				}
			}
			return array_keys( $seen );
		};
		$p1 = $get( 'P1' );
		$classes = $p1;
		foreach ( $p1 as $c ) {
			$classes = array_merge( $classes, $anc( $c ) );
		}
		$classes = array_values( array_unique( $classes ) );
		$has = static fn ( array $a, array $b ): bool => (bool)array_intersect( $a, $b );

		foreach ( $this->rules['closed_classes'] as $c ) {
			$member = in_array( $id, $c['members'], true );
			if ( in_array( $c['class'], $classes, true ) && !$member ) {
				$add( "$name: instance of {$c['class']} {$c['name']}, which is closed to " . implode( ', ', $c['members'] ) );
			} elseif ( $member && $c['complete'] && !in_array( $c['class'], $p1, true ) ) {
				$add( "$name: must stay an instance of {$c['class']} {$c['name']}" );
			}
		}
		foreach ( array_intersect( $get( 'P2' ), $this->rules['no_subclass_of'] ) as $x ) {
			$add( "$name: subclass of $x is forbidden" );
		}
		// each class given more than once is its own violation, counted, so that one class's repair cannot hide another's growth
		foreach ( array_count_values( $p1 ) as $x => $k ) {
			if ( $k > 1 ) {
				$add( "$name: the same class twice ($x, $k times)", "$name: class $x more than once", [], $k - 1 );
			}
		}
		if ( $id !== '' && in_array( $id, $anc( $id ), true ) ) {
			$add( "$name: subclass of itself" );
		}
		foreach ( $this->rules['closed_parts'] as $w ) {
			if ( in_array( $w['whole'], $get( 'P39' ), true ) && !in_array( $id, $w['members'], true ) ) {
				$add( "$name: parts of {$w['name']} ({$w['whole']}) are closed" );
			}
		}
		foreach ( $this->rules['class_requires'] as $r ) {
			if ( $has( $classes, $r['classes'] ) && !$get( $r['property'] ) ) {
				$cs = array_values( array_intersect( $r['classes'], $classes ) );
				$add( "$name: class " . implode( ', ', $cs ) . " requires {$r['property']}", "$name: class requires {$r['property']}", $cs );
			}
		}
		foreach ( $this->rules['property_requires_class'] as $r ) {
			foreach ( $r['properties'] as $p ) {
				if ( $get( $p ) && !$has( $classes, $r['classes'] ) ) {
					$add( "$name: $p requires an instance of " . implode( ', ', $r['classes'] ), null, $get( $p ) );
				}
			}
		}
		foreach ( $this->rules['property_requires_property'] as $r ) {
			if ( $get( $r['property'] ) && !$get( $r['requires'] ) ) {
				$add( "$name: {$r['property']} requires {$r['requires']}", null, $get( $r['property'] ) );
			}
		}
		foreach ( $this->rules['property_excludes_class'] as $r ) {
			if ( $get( $r['property'] ) && in_array( $r['class'], $classes, true ) ) {
				$add( "$name: {$r['property']} excludes instance of {$r['class']}", null, $get( $r['property'] ) );
			}
		}
		$only = $this->rules['only_properties'][$id] ?? null;
		if ( $only !== null ) {
			foreach ( array_keys( $statements ) as $p ) {
				if ( !array_key_exists( $p, $only ) ) {
					$add( "$name: property $p is not allowed (only " . implode( ', ', array_keys( $only ) ) . ')', null, $get( $p ) );
				} elseif ( $only[$p] && ( $wrong = array_diff( $get( $p ), $only[$p] ) ) ) {
					$add( "$name: $p may only have " . implode( ', ', $only[$p] ), null, $wrong );
				}
			}
		}
		foreach ( $this->rules['forbidden'] as $f ) {
			if ( !in_array( $id, $f['items'], true ) ) {
				continue;
			}
			foreach ( (array)$f['property'] as $p ) {
				$v = $get( $p );
				if ( isset( $f['allowed'] ) ) {
					$v = array_diff( $v, $f['allowed'] );
				} elseif ( isset( $f['not'] ) ) {
					$v = array_intersect( $v, $f['not'] );
					if ( $p === 'P1' ) {
						$v = array_merge( $v, array_intersect( $classes, $f['not'] ) );
					}
				}
				if ( $v ) {
					$v = array_values( array_unique( $v ) );
					sort( $v );
					$add( "$name: $p " . implode( ', ', $v ) . ": {$f['why']}", "$name: $p forbidden: {$f['why']}", $v );
				}
			}
		}
		foreach ( $this->rules['property_subjects'] as $p => $s ) {
			if ( $get( $p ) && !in_array( $id, $s, true ) ) {
				$add( "$name: $p may be used only on " . implode( ', ', $s ), null, $get( $p ) );
			}
		}
		foreach ( $this->rules['property_values'] as $p => $s ) {
			if ( $wrong = array_diff( $get( $p ), $s ) ) {
				$add( "$name: $p may have only " . implode( ', ', $s ), null, $wrong );
			}
		}
		foreach ( $this->rules['exact_values'][$id] ?? [] as $p => $s ) {
			$v = array_values( array_unique( $get( $p ) ) );
			// extra and missing values are told apart, so that removing an extra value is a repair even while one is missing
			if ( $extra = array_values( array_diff( $v, $s ) ) ) {
				$add( "$name: $p may be only " . ( $s ? implode( ', ', $s ) : 'absent' ) . ', not ' . implode( ', ', $extra ),
					"$name: $p values beyond the exact ones", $extra );
			}
			if ( in_array( $p, [ 'P9', 'P10', 'P11' ], true ) && ( $missing = array_values( array_diff( $s, $v ) ) ) ) {
				$add( "$name: $p must be " . implode( ', ', $s ) . ', missing ' . implode( ', ', $missing ),
					"$name: $p values missing from the exact ones", $missing );
			}
		}
		foreach ( $this->rules['qualifiers'] as $p => $q ) {
			if ( $get( $p ) ) {
				$add( "$name: $p is a qualifier only (of " . implode( ', ', $q['of'] ) . ')', null, $get( $p ) );
			}
			foreach ( $statements as $sp => $list ) {
				foreach ( $list as $i => $s ) {
					// statements with the same value are told apart by their ID (by their place, if they have none)
					$sid = $s['id'] ?? "{$s['v']}#$i";
					$qv = $s['q'][$p] ?? [];
					if ( $qv && !in_array( $sp, $q['of'], true ) ) {
						$add( "$name: $p qualifies only " . implode( ', ', $q['of'] ) . ", not $sp", "$name: $p qualifies $sp $sid", $qv );
					} elseif ( in_array( $sp, $q['of'], true ) ) {
						$wrong = isset( $q['values'] ) ? array_values( array_unique( array_diff( $qv, $q['values'] ) ) ) : [];
						if ( $wrong ) {
							$add( "$name: $p on $sp may be only " . implode( ', ', $q['values'] ) . ', not ' . implode( ', ', $wrong ),
								"$name: $p values on $sp $sid", $wrong );
						}
						if ( isset( $q['languages'] ) ) {
							// a monolingual text value is its JSON ({"text":..,"language":..}), see statementsFromJson; the offending
							// values themselves go in vals, so an added one is never taken for one already there
							$ln = [];
							$bad = [];
							foreach ( $qv as $x ) {
								$d = json_decode( $x, true );
								// a value with no language (somevalue, novalue, another type) is never in the list
								$l = is_array( $d ) && isset( $d['language'] ) ? $d['language'] : "(no language: $x)";
								if ( !in_array( $l, $q['languages'], true ) ) {
									$ln[] = $l;
									$bad[] = $x;
								}
							}
							if ( $bad ) {
								$add( "$name: $p on $sp may be only in " . implode( ', ', $q['languages'] ) . ', not ' . implode( ', ', array_values( array_unique( $ln ) ) ),
									"$name: $p languages on $sp $sid", array_values( array_unique( $bad ) ) );
							}
						}
						if ( !empty( $q['exactly_one'] ) && count( $qv ) !== 1 ) {
							$add( "$name: each $sp needs exactly one $p (" . count( $qv ) . " on {$s['v']})",
								"$name: one $p on $sp $sid", [], count( $qv ) - 1 );
						}
					}
				}
			}
		}
		return $out;
	}
}
