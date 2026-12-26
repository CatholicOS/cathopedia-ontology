<?php
namespace OntologyRules;

/** Checks one entity's statements against rules.json. No MediaWiki dependency. */
class RuleChecker {
	private array $rules;

	public function __construct( array $rules ) {
		$this->rules = $rules;
	}

	public static function fromFile( string $file ): self {
		return new self( json_decode( file_get_contents( $file ), true, 32, JSON_THROW_ON_ERROR ) );
	}

	/**
	 * @param string $id the entity's ID, or '' for a new entity
	 * @param array<string,string[]> $claims property ID => values (item ID or text), deprecated statements left out
	 * @return string[] the rules that are broken
	 */
	public function check( string $id, array $claims ): array {
		$bad = [];
		$name = $id === '' ? 'new item' : $id;
		$get = static fn ( string $p ): array => $claims[$p] ?? [];
		foreach ( $this->rules['closed_classes'] as $c ) {
			$in = in_array( $c['class'], $get( 'P1' ), true );
			$member = in_array( $id, $c['members'], true );
			if ( $in && !$member ) {
				$bad[] = "$name: {$c['name']} ({$c['class']}) is closed to " . implode( ', ', $c['members'] );
			} elseif ( $member && !$in && $c['complete'] ) {
				$bad[] = "$name: must stay an instance of {$c['name']} ({$c['class']})";
			}
		}
		foreach ( array_intersect( $get( 'P2' ), $this->rules['no_subclass_of'] ) as $x ) {
			$bad[] = "$name: nothing may be a subclass of $x";
		}
		if ( $id !== '' && in_array( $id, $get( 'P2' ), true ) ) {
			$bad[] = "$name: subclass of itself";
		}
		foreach ( $this->rules['closed_parts'] as $w ) {
			if ( in_array( $w['whole'], $get( 'P39' ), true ) && !in_array( $id, $w['members'], true ) ) {
				$bad[] = "$name: the parts of {$w['name']} ({$w['whole']}) are closed";
			}
		}
		foreach ( $this->rules['class_requires'] as $r ) {
			if ( array_intersect( $get( 'P1' ), $r['classes'] ) && !$get( $r['property'] ) ) {
				$bad[] = "$name: this class requires {$r['property']}";
			}
		}
		foreach ( $this->rules['property_requires_class'] as $r ) {
			foreach ( $r['properties'] as $p ) {
				if ( $get( $p ) && !array_intersect( $get( 'P1' ), $r['classes'] ) ) {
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
			if ( $get( $r['property'] ) && in_array( $r['class'], $get( 'P1' ), true ) ) {
				$bad[] = "$name: {$r['property']} excludes instance of {$r['class']}";
			}
		}
		$only = $this->rules['only_properties'][$id] ?? null;
		if ( $only !== null ) {
			foreach ( array_keys( $claims ) as $p ) {
				if ( !array_key_exists( $p, $only ) ) {
					$bad[] = "$name: $p is not allowed here";
				} elseif ( $only[$p] && array_diff( $get( $p ), $only[$p] ) ) {
					$bad[] = "$name: $p may only be " . implode( ', ', $only[$p] );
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
				}
				if ( $v ) {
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
				$bad[] = "$name: $p may only be " . implode( ', ', $s );
			}
		}
		foreach ( $this->rules['exact_values'][$id] ?? [] as $p => $s ) {
			$v = $get( $p );
			sort( $v );
			sort( $s );
			if ( $v !== $s ) {
				$bad[] = "$name: $p must be exactly " . ( $s ? implode( ', ', $s ) : 'absent' );
			}
		}
		return $bad;
	}
}
