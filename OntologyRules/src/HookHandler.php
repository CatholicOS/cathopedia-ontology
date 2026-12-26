<?php
namespace OntologyRules;

use MediaWiki\Content\Content;
use MediaWiki\Context\IContextSource;
use MediaWiki\Hook\EditFilterMergedContentHook;
use MediaWiki\Status\Status;
use MediaWiki\User\User;
use Wikibase\DataModel\Entity\EntityDocument;
use Wikibase\DataModel\Entity\EntityIdValue;
use Wikibase\DataModel\Snak\PropertyValueSnak;
use Wikibase\DataModel\Statement\Statement;
use Wikibase\DataModel\Statement\StatementListProvider;
use Wikibase\Repo\Content\EntityContent;
use Wikibase\Repo\WikibaseRepo;

class HookHandler implements EditFilterMergedContentHook {
	/** @inheritDoc */
	public function onEditFilterMergedContent( IContextSource $context, Content $content, Status $status, $summary, User $user, $minoredit ) {
		if ( !$content instanceof EntityContent ) {
			return true;
		}
		$checker = RuleChecker::fromFile( __DIR__ . '/../rules.json' );
		if ( $content->isRedirect() ) {
			$id = $content->getEntityRedirect()->getEntityId()->getSerialization();
			$bad = $checker->check( $id, [] );
		} else {
			$entity = $content->getEntity();
			$id = $entity->getId() ? $entity->getId()->getSerialization() : '';
			$bad = $checker->check( $id, $this->claims( $entity ) );
			if ( $bad && $id !== '' ) {
				// what is already broken does not block a later edit, only what this edit breaks
				$old = WikibaseRepo::getEntityLookup()->getEntity( $entity->getId() );
				if ( $old ) {
					$bad = array_diff( $bad, $checker->check( $id, $this->claims( $old ) ) );
				}
			}
		}
		if ( $bad ) {
			$status->fatal( 'ontologyrules-refused', wfEscapeWikiText( implode( '; ', $bad ) ) );
			return false;
		}
		return true;
	}

	/** @return array<string,string[]> */
	private function claims( EntityDocument $entity ): array {
		$out = [];
		if ( !$entity instanceof StatementListProvider ) {
			return $out;
		}
		foreach ( $entity->getStatements()->toArray() as $s ) {
			if ( $s->getRank() === Statement::RANK_DEPRECATED ) {
				continue;
			}
			$snak = $s->getMainSnak();
			$value = $snak->getType();
			if ( $snak instanceof PropertyValueSnak ) {
				$v = $snak->getDataValue();
				$value = $v instanceof EntityIdValue ? $v->getEntityId()->getSerialization() : $v->getHash();
			}
			$out[$snak->getPropertyId()->getSerialization()][] = $value;
		}
		return $out;
	}
}
