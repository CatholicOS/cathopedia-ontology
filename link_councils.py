#!/usr/bin/env python3
"""The ecumenical councils of create_councils.py (doc13, approved 2026-12-28): links each item to its Italian
Cathopedia article with sitelinks.run, which checks every item's label and links first, tests a fresh rendering of
each article and takes out a link that fails. Dry run unless --apply."""
from sitelinks import run

LINKS = [("Q7974", "Concilio di Nicea II"), ("Q7975", "Concilio di Costantinopoli IV"), ("Q7976", "Concilio Lateranense I"),
         ("Q7977", "Concilio Lateranense II"), ("Q7978", "Concilio Lateranense III"), ("Q7979", "Concilio di Lione I"),
         ("Q7980", "Concilio di Vienne"), ("Q7981", "Concilio di Costanza"), ("Q7982", "Concilio Lateranense V"),
         ("Q7983", "Concilio di Trento"), ("Q7984", "Concilio Vaticano I"), ("Q7985", "Concilio Vaticano II"),
         ("Q29", "Concilio di Lione II")]

if __name__ == "__main__":
    run([(q, t, t) for q, t in LINKS])  # each item's Italian label is its article's title
