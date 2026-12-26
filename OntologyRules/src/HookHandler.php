<?php
namespace OntologyRules;

use MediaWiki\Content\Content;
use MediaWiki\Context\IContextSource;
use MediaWiki\Hook\EditFilterMergedContentHook;
use MediaWiki\Status\Status;
use MediaWiki\User\User;
use Wikibase\DataModel\Entity\EntityDocument;
use Wikibase\DataModel\Entity\EntityIdValue;
use Wikibase\DataModel\Entity\ItemId;
use Wikibase\DataModel\Snak\PropertyValueSnak;
use Wikibase\DataModel\Snak\Snak;
use Wikibase\DataModel\Statement\Statement;
use Wikibase\DataModel\Statement\StatementListProvider;
use Wikibase\Repo\Content\EntityContent;
use Wikibase\Repo\WikibaseRepo;
use DataValues\StringValue;

class HookHandler implements EditFilterMergedContentHook {
	/** @var array<string,string[]> P2 values of the classes looked up during this request */
	private array $superclasses = [];

	/** @inheritDoc */
	public function onEditFilterMergedContent( IContextSource $context, Content $content, Status $status, $summary, User $user, $minoredit ) {
		if ( !$content instanceof EntityContent ) {
			return true;
		}
		$checker = RuleChecker::fromFile( __DIR__ . '/../rules.json' );
		if ( $content->isRedirect() ) {
			$id = $content->getEntityRedirect()->getEntityId()->getSerialization();
			$bad = $checker->check( $id, [], [ $this, 'superclassesOf' ] );
		} else {
			$entity = $content->getEntity();
			$id = $entity->getId() ? $entity->getId()->getSerialization() : '';
			$bad = $checker->check( $id, $this->statements( $entity ), [ $this, 'superclassesOf' ] );
			if ( $bad && $id !== '' ) {
				// what is already broken does not block a later edit, only what this edit breaks
				$old = WikibaseRepo::getEntityLookup()->getEntity( $entity->getId() );
				if ( $old ) {
					$bad = array_diff( $bad, $checker->check( $id, $this->statements( $old ), [ $this, 'superclassesOf' ] ) );
				}
			}
		}
		if ( $bad ) {
			$status->fatal( 'ontologyrules-refused', wfEscapeWikiText( implode( '; ', $bad ) ) );
			return false;
		}
		return true;
	}

	/**
	 * The P2 (subclass of) values of an item, read from the repository; [] for anything that is not an existing item.
	 * @return string[]
	 */
	public function superclassesOf( string $id ): array {
		if ( !isset( $this->superclasses[$id] ) ) {
			$this->superclasses[$id] = [];
			try {
				$entity = WikibaseRepo::getEntityLookup()->getEntity( new ItemId( $id ) );
			} catch ( \InvalidArgumentException $e ) {
				$entity = null;
			}
			if ( $entity ) {
				$this->superclasses[$id] = array_column( $this->statements( $entity )['P2'] ?? [], 'v' );
			}
		}
		return $this->superclasses[$id];
	}

	private function value( Snak $snak ): string {
		if ( !$snak instanceof PropertyValueSnak ) {
			return $snak->getType();
		}
		$v = $snak->getDataValue();
		if ( $v instanceof EntityIdValue ) {
			return $v->getEntityId()->getSerialization();
		}
		return $v instanceof StringValue ? $v->getValue() : $v->getHash();
	}

	/**
	 * The entity's statements, deprecated ones left out, in the form RuleChecker::check() takes.
	 * @return array<string,list<array{v:string,q:array<string,string[]>}>>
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
			$out[$s->getMainSnak()->getPropertyId()->getSerialization()][] = [ 'v' => $this->value( $s->getMainSnak() ), 'q' => $q ];
		}
		return $out;
	}
}
