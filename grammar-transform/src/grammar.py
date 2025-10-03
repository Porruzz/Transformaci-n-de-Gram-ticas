# -*- coding: utf-8 -*-
from typing import Dict, List, Set, Tuple

EPS = "ε"

class Grammar:
    def __init__(self, start: str, prods: Dict[str, List[List[str]]]):
        self.start = start
        self.prods = prods
        self.nonterminals: Set[str] = set(prods.keys())
        syms = set()
        for alts in prods.values():
            for rhs in alts: syms.update(rhs)
        self.terminals: Set[str] = {x for x in syms if x not in self.nonterminals and x != EPS}

    def copy(self) -> "Grammar":
        return Grammar(self.start, {A: [rhs[:] for rhs in alts] for A, alts in self.prods.items()})

    def __str__(self) -> str:
        lines = []
        for A, alts in self.prods.items():
            parts = [" ".join(rhs) if rhs else EPS for rhs in alts]
            lines.append(f"{A} -> " + " | ".join(parts))
        return "\n".join(lines)

def _parse_rhs(rhs: str) -> List[List[str]]:
    alts = []
    for alt in rhs.split("|"):
        alt = alt.strip()
        if alt == "" or alt == EPS: alts.append([EPS])
        else: alts.append(alt.split())
    return alts

def load_grammar(path: str) -> Grammar:
    prods: Dict[str, List[List[str]]] = {}
    start = None
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"): continue
            if "->" not in line: raise ValueError(f"Línea inválida: {line}")
            left, right = line.split("->", 1)
            A = left.strip()
            prods.setdefault(A, []).extend(_parse_rhs(right.strip()))
            if start is None: start = A
    if not start: raise ValueError("Gramática vacía")
    return Grammar(start, prods)

def pretty(G: Grammar) -> str:
    return str(G)
