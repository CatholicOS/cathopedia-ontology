#!/usr/bin/env python3
"""The heresies and councils of create_heresies.py (approved 2026-12-28): links each item to its Italian Cathopedia
article with sitelinks.run, which checks every item's label and links first, tests a fresh rendering of each
article and takes out a link that fails. Dry run unless --apply."""
from sitelinks import run

LINKS = [("Q7958", "Concilio di Roma (382)", "Concilio di Roma del 382"),
         ("Q7959", "Concilio di Francoforte (794)", "Concilio di Francoforte del 794"),
         ("Q7960", "Arianesimo", "arianesimo"), ("Q7963", "Pneumatomachi", "pneumatomachismo"),
         ("Q7967", "Apollinarismo", "apollinarismo"), ("Q7969", "Monofisismo", "monofisismo"), ("Q7971", "Docetismo", "docetismo")]

if __name__ == "__main__":
    run(LINKS)
