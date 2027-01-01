<?php
namespace OntologyRules;

use MediaWiki\Content\Content;
use MediaWiki\Context\IContextSource;
use MediaWiki\Hook\EditFilterMergedContentHook;
use MediaWiki\MediaWikiServices;
use MediaWiki\Status\Status;
use MediaWiki\Title\Title;
use MediaWiki\User\User;
use Wikibase\DataModel\Entity\EntityDocument;
use Wikibase\DataModel\Entity\EntityIdValue;
use Wikibase\DataModel\Entity\EntityId;
use Wikibase\DataModel\Entity\EntityIdParsingException;
use Wikibase\DataModel\Snak\PropertyValueSnak;
use Wikibase\DataModel\Snak\Snak;
use Wikibase\DataModel\Statement\Statement;
use Wikibase\DataModel\Statement\StatementListProvider;
use Wikibase\Repo\Content\EntityContent;
use Wikibase\Repo\WikibaseRepo;
use DataValues\MonolingualTextValue;
use DataValues\StringValue;

class HookHandler implements EditFilterMergedContentHook {
	/** @var array<string,string[]> P2 values of the classes looked up during this request */
	private array $superclasses = [];

	/** @inheritDoc */
	public function onEditFilterMergedContent( IContextSource $context, Content $content, Status $status, $summary, User $user, $minoredit ) {
		if ( !$content instanceof EntityContent ) {
			return true;
		}
		$this->superclasses = [];
		$checker = RuleChecker::fromFile( __DIR__ . '/../rules.json' );
		$sup = [ $this, 'superclassesOf' ];
		if ( $content->isRedirect() ) {
			$entityId = $content->getEntityRedirect()->getEntityId();
			$new = [];
		} else {
			$entity = $content->getEntity();
			$entityId = $entity->getId();
			$new = $this->statements( $entity );
		}
		$id = $entityId ? $entityId->getSerialization() : '';
		$old = $entityId ? WikibaseRepo::getEntityLookup()->getEntity( $entityId ) : null;
		$oldStatements = $old ? $this->statements( $old ) : [];
		// what is already broken does not block a later edit, only what this edit breaks
		$bad = RuleChecker::newViolations( $checker->violations( $id, $new, $sup ), $old ? $checker->violations( $id, $oldStatements, $sup ) : [] );
		if ( $old ) {
			$bad = array_merge( $bad, $checker->dependentViolations( $id, array_column( $oldStatements['P2'] ?? [], 'v' ),
				array_column( $new['P2'] ?? [], 'v' ), [ $this, 'linksTo' ], [ $this, 'statementsOf' ], $sup ) );
		}
		if ( $bad ) {
			$status->fatal( 'ontologyrules-refused', wfEscapeWikiText( implode( '; ', $bad ) ) );
			return false;
		}
		return true;
	}

	/**
	 * The P2 (subclass of) values of an entity, read from the repository; [] for anything that does not exist.
	 * @return string[]
	 */
	public function superclassesOf( string $id ): array {
		if ( !isset( $this->superclasses[$id] ) ) {
			$this->superclasses[$id] = [];
			$eid = $this->entityId( $id );
			$entity = $eid ? WikibaseRepo::getEntityLookup()->getEntity( $eid ) : null;
			if ( $entity ) {
				$this->superclasses[$id] = array_column( $this->statements( $entity )['P2'] ?? [], 'v' );
			}
		}
		return $this->superclasses[$id];
	}

	/**
	 * The entities among the first $max pages that link to the entity $id (Wikibase records a link for every entity used
	 * as a value), the rows read for them, and whether there are no more links than those.
	 * @return array{ids:string[],rows:int,complete:bool}
	 */
	public function linksTo( string $id, int $max ): array {
		$eid = $this->entityId( $id );
		$title = $eid ? WikibaseRepo::getEntityTitleStoreLookup()->getTitleForId( $eid ) : null;
		if ( !$title ) {
			return [ 'ids' => [], 'rows' => 0, 'complete' => true ];
		}
		$ids = WikibaseRepo::getEntityIdLookup();
		$cache = MediaWikiServices::getInstance()->getBacklinkCacheFactory()->getBacklinkCache( $title );
		// the factory keeps its last cache, and a cache keeps its full results: a script saving several entities would read
		// stale links. A start ID bypasses those results, so this always reads the database. One row more than $max tells
		// whether there are more.
		$out = [];
		$rows = 0;
		foreach ( $cache->getLinkPages( 'pagelinks', 1, false, max( 0, $max ) + 1 ) as $page ) {
			if ( ++$rows > $max ) {
				return [ 'ids' => $out, 'rows' => $max, 'complete' => false ];
			}
			$eid = $ids->getEntityIdForTitle( Title::newFromPageIdentity( $page ) );
			if ( $eid ) {
				$out[] = $eid->getSerialization();
			}
		}
		return [ 'ids' => $out, 'rows' => $rows, 'complete' => true ];
	}

	/** The current statements of an entity (item or property), as RuleChecker takes them; null if there is no such entity. */
	public function statementsOf( string $id ): ?array {
		$eid = $this->entityId( $id );
		$entity = $eid ? WikibaseRepo::getEntityLookup()->getEntity( $eid ) : null;
		return $entity ? $this->statements( $entity ) : null;
	}

	/** The ID of an item or a property; null for anything else. */
	private function entityId( string $id ): ?EntityId {
		try {
			return WikibaseRepo::getEntityIdParser()->parse( $id );
		} catch ( EntityIdParsingException $e ) {
			return null;
		}
	}

	private function value( Snak $snak ): string {
		if ( !$snak instanceof PropertyValueSnak ) {
			return $snak->getType();
		}
		$v = $snak->getDataValue();
		if ( $v instanceof EntityIdValue ) {
			return $v->getEntityId()->getSerialization();
		}
		if ( $v instanceof MonolingualTextValue ) {
			// the JSON statementsFromJson() gives, so a rule can read the language
			return json_encode( [ 'text' => $v->getText(), 'language' => $v->getLanguageCode() ] );
		}
		return $v instanceof StringValue ? $v->getValue() : $v->getHash();
	}

	/**
	 * The entity's statements, deprecated ones left out, in the form RuleChecker::check() takes.
	 * @return array<string,list<array{v:string,q:array<string,string[]>,id:?string}>>
	 */
	private function statements( EntityDocument $entity ): array {
		$out = [];
		if ( !$entity instanceof StatementListProvider ) {
			return $out;
		}
		foreach ( $entity->getStatements()->toArray() as $s ) {
			if ( $s->getRank() === Statement::RANK_DEPRECATED ) {
				continue;
			}
			$q = [];
			foreach ( $s->getQualifiers() as $qs ) {
				$q[$qs->getPropertyId()->getSerialization()][] = $this->value( $qs );
			}
			$out[$s->getMainSnak()->getPropertyId()->getSerialization()][] = [ 'v' => $this->value( $s->getMainSnak() ), 'q' => $q,
				'id' => $s->getGuid() ];
		}
		return $out;
	}
}
