# `strategy-results.md` template

One document at the workspace root with the results of every strategy evaluated so far, across all runs. It is written in the language of the existing document (the user's language when it does not exist yet). The skeleton below uses Spanish headings because that is the language of the current document.

## How to fill it

- **Sources.** Every figure comes from the `run_log/` of the experiment and the output of `trading-engine backtest`. Never from memory. A figure that was not recorded is written `n/d`, never estimated.
- **One row per strategy, one row per re-test.** A re-test of a strategy with the same rules over a longer period is a new row with its own number, and its description says which strategy it repeats.
- **Table columns, in this order:** `#`, `Estrategia`, `TF`, `Ventanas`, `Trades`, `Neto`, `Rentabilidad anual`, `Break-even`, `Folds +`, `Aleatorio`, `DSR`, `IC (t)`, `Estado`. The table is not split by round or run; `Ventanas` carries the validation span instead.
- **Neto** is the net return after costs, compounded over all validation windows.
- **Rentabilidad anual** is the net projected to one year, compounding at the same pace: `(1 + neto) ** (365 / dias_de_validacion) - 1`, where `dias_de_validacion` is the number of validation windows times the window length in days. Compute it with a script, not by hand:
  ```
  python -c "neto, dias = 0.1167, 900; print(f'{((1 + neto) ** (365 / dias) - 1) * 100:+.2f}%')"
  ```
  Strategies without trades or without a net return get `n/a`. The note under the table must say that the figure extrapolates a compounded return, is not a 12-month observation, and is noisy with few windows (4 windows are 120 days).
- **Estado** is the `status` of `strategy.md`: `profitable`, `inconclusive` or `rejected` (written in the document's language).
- **Order.** By strategy number, which is the order of discovery.
- **Update, do not regenerate.** Add the new rows, details and conclusions to the existing document. Touch an earlier figure only to correct it against its `run_log`, and say so in the commit message.

## Skeleton

```markdown
# Resultados del descubrimiento de estrategias

<N> estrategias evaluadas hasta <fecha> con `/trading:discover`, sobre <activos>. Es investigación y simulación, no una recomendación de inversión. <Veredicto en una frase: cuántas cumplieron los criterios de rentabilidad.>

<Dónde viven los experimentos completos y enlace al Anexo A.>

## 1. Resultados de las <N> estrategias

<Una sola tabla con las columnas indicadas arriba.>

<Notas bajo la tabla: qué es cada columna, cómo se calcula la rentabilidad anual y sus límites, y el neto por tramo cuando una estrategia es un re-test.>

## 2. Detalle de las estrategias

<Reglas de salida comunes a todas, en una frase.>

### <n>. `<nombre_de_la_estrategia>`

- **Activo:** <SYMBOL y mercado>
- **Temporalidad:** <cadencia>
- **Descripción:** <Qué hace, con los indicadores, ventanas y umbrales de la regla. Sin resultados.>
- **Run:** <id de ejecución>

## 3. Conclusiones

### 3.1 Veredicto
<Cuántas cumplen los criterios. Si ninguna, decirlo tal cual.>

### 3.2 Mejores estrategias encontradas
<Tabla de las estrategias con neto positivo y estado `profitable` o `inconclusive`, con neto, rentabilidad anual, estado y qué dicen las pruebas (criterios que pasa y que falla). Debajo, en otra tabla, las de neto positivo que fueron rechazadas y por qué no sirven.>

### 3.3 Lectura de la mejor candidata
<Rentabilidad en términos absolutos, sensibilidad a costos y límite estadístico. Enlace al Anexo B.>

### 3.4 Hallazgos transversales
<Lo aprendido entre estrategias: qué familias de reglas fallan y por qué.>

## Anexo A. Cómo se evaluó
<Activo y fuente, holdout, validación walk-forward, rondas, cuenta simulada, salidas, ejecución, costos, qué queda fuera del modelo, criterios de rentabilidad.>

## Anexo B. La candidata más fuerte: `<nombre>`
<Revisión de sesgos y de interpretación: look-ahead, costos, régimen, Deflated Sharpe, muestra, control aleatorio, búsqueda.>

## Anexo C. Limitaciones
## Anexo D. Pendientes
```

## Rules for section 3

- **Best strategies** lists only strategies with a positive net return, and ranks them by how many criteria they pass. State plainly which criteria each one fails.
- A strategy whose status is `rejected` is never presented as profitable. Rejected ones with a positive net go in the second table with the reason (refuted by a longer re-test, break-even below 2x, short sample, and so on).
- When no strategy meets all the criteria, section 3.1 says so, and the strongest candidate is described as a candidate, not as a conclusion.
- Never mention a holdout result unless the user asked for it and the pipeline was frozen.

## Committing the document

The document is versioned on the `strategy-results` branch of the plugin repository, as `docs/strategy-results.md`. The code of the strategies that are `profitable`, or `inconclusive` with a positive net return, goes on the same branch under `docs/strategies/<name>/` (without `run_log/`). Nothing else is committed there. The procedure is in the `strategy-results.md` section of `SKILL.md`.
