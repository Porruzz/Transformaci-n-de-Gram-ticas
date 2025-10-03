Proyecto: Transformación de Gramáticas + FIRST/FOLLOW/PREDICT (Kali + Python)
🎯 Objetivo

Presentación 7: aplicar transformaciones a gramáticas (eliminar recursión izquierda —y si se requiere: ε, unitarias, inútiles, factorizar—).

Presentación 6: calcular FIRST, FOLLOW, PREDICT y tabla LL(1) sobre las gramáticas finales.

Trabajamos con dos mini-proyectos:

grammar-transform/ → transforma gramáticas.

first-follow-predict/ → calcula FIRST/FOLLOW/PREDICT y tabla LL(1).

🗂️ Estructura mínima
~/Escritorio/
├─ grammar-transform/
│  ├─ grammars/
│  │  ├─ ej1.txt
│  │  ├─ ej2.txt
│  │  └─ ej3.txt
│  └─ src/ (main.py, grammar.py, transform.py)
└─ first-follow-predict/
   ├─ grammars/
   │  ├─ ej1_final.txt
   │  ├─ ej2_final.txt
   │  └─ ej3_final.txt
   └─ src/ (main.py, grammar.py, first_follow.py, predict.py)


Formato de gramática: A -> α | β (símbolos separados por espacios, ε para epsilon, # comentarios).

⚙️ Requisitos

Python 3 (sin dependencias externas).

Ejecutar desde cada carpeta con python -m src.main ....

🚀 Flujo de uso (rápido)
Ejercicio 1 — Eliminar recursión izquierda y luego FIRST/FOLLOW/PREDICT

Transformar (en grammar-transform/):

cd ~/Escritorio/grammar-transform
python -m src.main --grammar grammars/ej1.txt --leftrec \
| awk '/^== sin rec\. izq\. ==/{flag=1; next} flag{print}' \
> ../first-follow-predict/grammars/ej1_final.txt


Calcular FIRST/FOLLOW/PREDICT + LL(1) (en first-follow-predict/):

cd ~/Escritorio/first-follow-predict
python -m src.main --grammar grammars/ej1_final.txt --table

Ejercicio 2 — Solo FIRST/FOLLOW/PREDICT (no requiere transformaciones)
cd ~/Escritorio/first-follow-predict
# puedes copiar el original si lo tienes en el otro repo
# cp ../grammar-transform/grammars/ej2.txt grammars/ej2_final.txt
python -m src.main --grammar grammars/ej2.txt --table
# (o con ej2_final.txt si prefieres)

Ejercicio 3 — Eliminar recursión izquierda y luego FIRST/FOLLOW/PREDICT

Transformar:

cd ~/Escritorio/grammar-transform
python -m src.main --grammar grammars/ej3.txt --leftrec \
| awk '/^== sin rec\. izq\. ==/{flag=1; next} flag{print}' \
> ../first-follow-predict/grammars/ej3_final.txt


Calcular:

cd ~/Escritorio/first-follow-predict
python -m src.main --grammar grammars/ej3_final.txt --table

🧪 Qué estamos resolviendo

Transformación (P7):

Eliminar recursión izquierda (directa e indirecta).

(Opcional si el ejercicio lo pide) eliminar ε, unitarias, símbolos inútiles, factorizar.

Mostramos gramática original y gramática transformada.

Análisis (P6):

Cálculo de FIRST y FOLLOW para cada no terminal.

PREDICT por producción.

Tabla LL(1) y reporte de conflictos (si no es LL(1)).

📝 Tips útiles

Si quieres guardar la gramática transformada sin usar awk, añade un flag --save en grammar-transform/src/main.py (opcional) y úsalo así:

python -m src.main --grammar grammars/ej1.txt --leftrec --save ../first-follow-predict/grammars/ej1_final.txt


Si ves que una gramática explota en alternativas (muchas '), no uses --pipeline; corre solo lo que pide el ejercicio (normalmente --leftrec).

✅ Resultado esperado (ejemplos cortos)

Ej1 (tras --leftrec): B queda sin rec. izq.; S, A, C, D, E se preservan.

Ej2: corre directo --table.

Ej3 (tras --leftrec): S -> A B C S', S' -> uno S' | ε y el resto igual.
