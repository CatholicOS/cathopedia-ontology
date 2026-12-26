<?php
namespace OntologyRules;

/**
 * Checks one entity's statements against rules.json, as check_rules.py does for the whole repository.
 * No MediaWiki dependency.
 *
 * Statements are given as property ID => list of [ 'v' => value, 'q' => [ qualifier property ID => values ] ],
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
				$out[$p][] = [ 'v' => $value( $s['mainsnak'] ), 'q' => $q ];
			}
		}
		return $out;
	}

	/**
	 * @param string $id the entity's ID, or '' for a new entity
	 * @param array<string,list<array{v:string,q:array<string,string[]>}>> $statements
	 * @param callable|null $superclasses string $id => string[]: the P2 values of another entity
	 * @return string[] the rules that are broken
	 */
	public function check( string $id, array $statements, ?callable $superclasses = null ): array {
		$bad = [];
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
				$bad[] = "$name: instance of {$c['class']} {$c['name']}, which is closed to " . implode( ', ', $c['members'] );
			} elseif ( $member && $c['complete'] && !in_array( $c['class'], $p1, true ) ) {
				$bad[] = "$name: must stay an instance of {$c['class']} {$c['name']}";
			}
		}
		foreach ( array_intersect( $get( 'P2' ), $this->rules['no_subclass_of'] ) as $x ) {
			$bad[] = "$name: subclass of $x is forbidden";
		}
		if ( count( $p1 ) !== count( array_unique( $p1 ) ) ) {
			$bad[] = "$name: the same class twice";
		}
		if ( $id !== '' && in_array( $id, $anc( $id ), true ) ) {
			$bad[] = "$name: subclass of itself";
		}
		foreach ( $this->rules['closed_parts'] as $w ) {
			if ( in_array( $w['whole'], $get( 'P39' ), true ) && !in_array( $id, $w['members'], true ) ) {
				$bad[] = "$name: parts of {$w['name']} ({$w['whole']}) are closed";
			}
		}
		foreach ( $this->rules['class_requires'] as $r ) {
			if ( $has( $classes, $r['classes'] ) && !$get( $r['property'] ) ) {
				$bad[] = "$name: class " . implode( ', ', array_intersect( $r['classes'], $classes ) ) . " requires {$r['property']}";
			}
		}
		foreach ( $this->rules['property_requires_class'] as $r ) {
			foreach ( $r['properties'] as $p ) {
				if ( $get( $p ) && !$has( $classes, $r['classes'] ) ) {
					$bad[] = "$name: $p requires an instance of " . implode( ', ', $r['classes'] );
				}
			}
		}
		foreach ( $this->rules['property_requires_property'] as $r ) {
			if ( $get( $r['property'] ) && !$get( $r['requires'] ) ) {
				$bad[] = "$name: {$r['property']} requires {$r['requires']}";
			}
		}
		foreach ( $this->rules['property_excludes_class'] as $r ) {
			if ( $get( $r['property'] ) && in_array( $r['class'], $classes, true ) ) {
				$bad[] = "$name: {$r['property']} excludes instance of {$r['class']}";
			}
		}
		$only = $this->rules['only_properties'][$id] ?? null;
		if ( $only !== null ) {
			foreach ( array_keys( $statements ) as $p ) {
				if ( !array_key_exists( $p, $only ) ) {
					$bad[] = "$name: property $p is not allowed (only " . implode( ', ', array_keys( $only ) ) . ')';
				} elseif ( $only[$p] && array_diff( $get( $p ), $only[$p] ) ) {
					$bad[] = "$name: $p may only have " . implode( ', ', $only[$p] );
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
					$bad[] = "$name: $p " . implode( ', ', $v ) . ": {$f['why']}";
				}
			}
		}
		foreach ( $this->rules['property_subjects'] as $p => $s ) {
			if ( $get( $p ) && !in_array( $id, $s, true ) ) {
				$bad[] = "$name: $p may be used only on " . implode( ', ', $s );
			}
		}
		foreach ( $this->rules['property_values'] as $p => $s ) {
			if ( array_diff( $get( $p ), $s ) ) {
				$bad[] = "$name: $p may have only " . implode( ', ', $s );
			}
		}
		foreach ( $this->rules['exact_values'][$id] ?? [] as $p => $s ) {
			$v = array_values( array_unique( $get( $p ) ) );
			if ( array_diff( $v, $s ) ) {
				$bad[] = "$name: $p may be only " . ( $s ? implode( ', ', $s ) : 'absent' );
			} elseif ( in_array( $p, [ 'P9', 'P10', 'P11' ], true ) && array_diff( $s, $v ) ) {
				$bad[] = "$name: $p must be " . ( $s ? implode( ', ', $s ) : 'absent' );
			}
		}
		foreach ( $this->rules['qualifiers'] as $p => $q ) {
			if ( $get( $p ) ) {
				$bad[] = "$name: $p is a qualifier only (of " . implode( ', ', $q['of'] ) . ')';
			}
			foreach ( $statements as $sp => $list ) {
				foreach ( $list as $s ) {
					$qv = $s['q'][$p] ?? [];
					if ( $qv && !in_array( $sp, $q['of'], true ) ) {
						$bad[] = "$name: $p qualifies only " . implode( ', ', $q['of'] ) . ", not $sp";
					} elseif ( in_array( $sp, $q['of'], true ) ) {
						$wrong = array_values( array_unique( array_diff( $qv, $q['values'] ) ) );
						if ( $wrong ) {
							$bad[] = "$name: $p on $sp may be only " . implode( ', ', $q['values'] ) . ', not ' . implode( ', ', $wrong );
						}
						if ( !empty( $q['exactly_one'] ) && count( $qv ) !== 1 ) {
							$bad[] = "$name: each $sp needs exactly one $p (" . count( $qv ) . " on {$s['v']})";
						}
					}
				}
			}
		}
		return array_values( array_unique( $bad ) );
	}
}
