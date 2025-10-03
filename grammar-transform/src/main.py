# -*- coding: utf-8 -*-
import argparse
from .grammar import load_grammar, pretty
from .transform import remove_epsilon, remove_unit, remove_useless, eliminate_left_recursion, left_factor

def main():
    ap = argparse.ArgumentParser(description="Transformaciones de Gramáticas")
    ap.add_argument("--grammar", required=True, help="Ruta a gramática (.txt)")
    ap.add_argument("--epsilon", action="store_true", help="Eliminar producciones ε")
    ap.add_argument("--unit", action="store_true", help="Eliminar producciones unitarias")
    ap.add_argument("--useless", action="store_true", help="Eliminar símbolos inútiles")
    ap.add_argument("--leftrec", action="store_true", help="Eliminar recursión izquierda (indirecta+inmediata)")
    ap.add_argument("--factor", action="store_true", help="Factorización por la izquierda")
    ap.add_argument("--pipeline", action="store_true",
        help="Pipeline recomendado: ε -> unit -> useless -> leftrec -> factor")
    args = ap.parse_args()

    G = load_grammar(args.grammar)
    print("== Gramática original ==")
    print(pretty(G))

    if args.pipeline:
        G = remove_epsilon(G)
        G = remove_unit(G)
        G = remove_useless(G)
        G = eliminate_left_recursion(G)
        G = left_factor(G)
        print("\n== Gramática transformada (pipeline) ==")
        print(pretty(G))
        return

    if args.epsilon:  G = remove_epsilon(G);  print("\n== sin ε ==");       print(pretty(G))
    if args.unit:     G = remove_unit(G);     print("\n== sin unitarias ==");print(pretty(G))
    if args.useless:  G = remove_useless(G);  print("\n== sin inútiles =="); print(pretty(G))
    if args.leftrec:  G = eliminate_left_recursion(G); print("\n== sin rec. izq. =="); print(pretty(G))
    if args.factor:   G = left_factor(G);     print("\n== factorizada ==");  print(pretty(G))

if __name__ == "__main__":
    main()
