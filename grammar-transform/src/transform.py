# -*- coding: utf-8 -*-
from typing import Dict, List, Set, Tuple
from itertools import product
from .grammar import Grammar, EPS

# --------- 1) Eliminación de producciones ε (excepto si S =>* ε, se conserva S -> ε) ----------
def remove_epsilon(G: Grammar) -> Grammar:
    G = G.copy()
    # 1) encontrar no terminales anulables (nullable)
    nullable: Set[str] = set()
    changed = True
    while changed:
        changed = False
        for A, alts in G.prods.items():
            for rhs in alts:
                if rhs == [EPS] or all(X in nullable for X in rhs):
                    if A not in nullable: nullable.add(A); changed = True
    # 2) para cada producción A -> X1 X2 ... Xn, generar variantes omitiendo subconjuntos anulables
    new_prods: Dict[str, List[List[str]]] = {A: [] for A in G.prods}
    for A, alts in G.prods.items():
        result = set()
        for rhs in alts:
            if rhs == [EPS]:
                continue
            positions = [i for i, X in enumerate(rhs) if X in nullable]
            # subconjuntos de posiciones anulables
            for mask in range(1 << len(positions)):
                cand = rhs[:]
                # eliminar en orden inverso para mantener índices
                to_drop = [positions[i] for i in range(len(positions)) if (mask >> i) & 1]
                for idx in sorted(to_drop, reverse=True): del cand[idx]
                if len(cand) == 0: cand = [EPS]
                result.add(tuple(cand))
        new_prods[A] = [list(t) for t in sorted(result)]
    # 3) si el inicial era anulable, conservamos S -> ε
    if G.start in nullable and [EPS] not in new_prods[G.start]:
        new_prods[G.start].append([EPS])
    return Grammar(G.start, new_prods)

# --------- 2) Eliminación de producciones unitarias A -> B ----------
def remove_unit(G: Grammar) -> Grammar:
    G = G.copy()
    unit: Dict[str, Set[str]] = {A: {A} for A in G.prods}
    changed = True
    while changed:
        changed = False
        for A, alts in G.prods.items():
            for rhs in alts:
                if len(rhs) == 1 and rhs[0] in G.prods:
                    B = rhs[0]
                    before = len(unit[A])
                    unit[A].update(unit[B])
                    changed |= (len(unit[A]) != before)
    new_prods: Dict[str, List[List[str]]] = {A: [] for A in G.prods}
    for A in G.prods:
        seen = set()
        for B in unit[A]:
            for rhs in G.prods[B]:
                if len(rhs) == 1 and rhs[0] in G.prods:  # unit, no copiar
                    continue
                t = tuple(rhs)
                if t not in seen:
                    new_prods[A].append(list(rhs)); seen.add(t)
    return Grammar(G.start, new_prods)

# --------- 3) Eliminación de símbolos inútiles (no generativos / no alcanzables) ----------
def remove_useless(G: Grammar) -> Grammar:
    G = G.copy()
    # generativos
    gen: Set[str] = set()
    changed = True
    while changed:
        changed = False
        for A, alts in G.prods.items():
            for rhs in alts:
                if all(X not in G.prods or X in gen for X in rhs):
                    if A not in gen: gen.add(A); changed = True
    G.prods = {A: [rhs for rhs in alts if all(X not in G.prods or X in gen for X in rhs)]
               for A, alts in G.prods.items() if A in gen}
    G.nonterminals = set(G.prods.keys())

    # alcanzables
    reach: Set[str] = {G.start}
    changed = True
    while changed:
        changed = False
        for A in list(reach):
            for rhs in G.prods.get(A, []):
                for X in rhs:
                    if X in G.prods and X not in reach:
                        reach.add(X); changed = True
    G.prods = {A: G.prods[A] for A in G.prods if A in reach}
    return G

# --------- 4) Eliminación de recursión izquierda (indirecta e inmediata) ----------
def eliminate_left_recursion(G: Grammar) -> Grammar:
    # algoritmo clásico de ordenación A1..An y sustitución
    order = list(G.prods.keys())
    P = {A: [rhs[:] for rhs in G.prods[A]] for A in order}
    for i, Ai in enumerate(order):
        # sustituir A_i -> A_j γ   (j < i)
        new_alts = []
        for rhs in P[Ai]:
            if len(rhs) >= 1 and rhs[0] in order[:i]:
                Aj = rhs[0]
                for delta in P[Aj]:
                    new_alts.append(delta + rhs[1:])
            else:
                new_alts.append(rhs)
        P[Ai] = new_alts
        # eliminar recursión izquierda inmediata en A_i
        alpha = [rhs[1:] for rhs in P[Ai] if len(rhs) >= 1 and rhs[0] == Ai]
        beta  = [rhs for rhs in P[Ai] if not (len(rhs) >= 1 and rhs[0] == Ai)]
        if alpha:
            Ai_ = f"{Ai}'"
            while Ai_ in P or Ai_ in G.prods: Ai_ += "'"  # evitar colisiones
            P[Ai] = [b + [Ai_] for b in beta]
            P[Ai_] = [a + [Ai_] for a in alpha] + [[EPS]]
            order.insert(i+1, Ai_)
    return Grammar(G.start, P)

# --------- 5) Factorización por la izquierda ----------
def left_factor(G: Grammar) -> Grammar:
    """
    Factorización por la izquierda: para cada A, busca el prefijo común no vacío
    de mayor longitud que aparece en >=2 alternativas y lo factoriza.
    Itera hasta que no haya más cambios. Maneja ε como sufijo cuando corresponde.
    """
    from copy import deepcopy

    def lcp_len(a, b):
        k = 0
        while k < len(a) and k < len(b) and a[k] == b[k] and a[k] != EPS:
            k += 1
        return k

    def new_name(base, used):
        name = base + "'"
        while name in used:
            name += "'"
        return name

    G = G.copy()
    changed_global = True
    while changed_global:
        changed_global = False
        used_names = set(G.prods.keys())

        for A in list(G.prods.keys()):
            alts = [rhs[:] for rhs in G.prods[A]]
            if len(alts) <= 1:
                continue

            # Busca el prefijo común más largo compartido por >= 2 alternativas
            best_k = 0
            best_prefix = None
            best_indices = None

            n = len(alts)
            for i in range(n):
                for j in range(i + 1, n):
                    k = lcp_len(alts[i], alts[j])
                    if k > best_k:
                        prefix = tuple(alts[i][:k])
                        # toma todas las alternativas que comparten EXACTO ese prefijo
                        idxs = [t for t, rhs in enumerate(alts) if tuple(rhs[:k]) == prefix]
                        if len(idxs) >= 2:
                            best_k = k
                            best_prefix = prefix
                            best_indices = idxs

            if best_k == 0:
                continue  # nada que factorizar para A

            # Creamos A' y reescribimos
            A_ = new_name(A, used_names | set(G.prods.keys()))
            used_names.add(A_)

            # Sufijos para A'
            suffixes = []
            for idx in sorted(best_indices):
                tail = alts[idx][best_k:]
                if len(tail) == 0:
                    suffixes.append([EPS])
                else:
                    suffixes.append(tail)

            # Alternativas de A que no estaban en el grupo
            remaining = [alts[i] for i in range(n) if i not in set(best_indices)]

            # Nueva A: (prefijo A') + remaining
            new_A = [list(best_prefix) + [A_]] + remaining

            G.prods[A] = new_A
            G.prods[A_] = suffixes

            changed_global = True  # hubo cambio; repetimos por si hay más
    return G

