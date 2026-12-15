# Resultados del descubrimiento de estrategias

Resumen de las 28 estrategias evaluadas hasta el 2026-12-15 con el flujo `/trading:discover` del plugin, sobre BTCUSDT perpetuo (Binance USD-M). Es investigación y simulación, no una recomendación de inversión. **Ninguna estrategia cumplió los criterios de rentabilidad.** Tres quedaron inconclusas con 6 de 7 criterios (20, 23 y 25) y todas fallan el mismo: el Deflated Sharpe.

Los experimentos completos (reglas, features, tests, conclusiones y registro de ejecuciones) viven en el workspace local de investigación (`C:\trading-lab\experiments\<nombre>`), no en este repositorio. Este documento recoge sus cifras y conclusiones. La metodología de evaluación y los criterios de rentabilidad están en el [Anexo A](#anexo-a-cómo-se-evaluó).

## 1. Resultados de las 28 estrategias

| # | Estrategia | TF | Ventanas | Trades | Neto | Rentabilidad anual | Break-even | Folds + | Aleatorio | DSR | IC (t) | Estado |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `trend_pullback_dry_volume_1h` | 1h | 4 | 0 | n/a | n/a | n/a | n/a | n/a | n/a | -0,079 (-1,65) | inconclusa |
| 2 | `liquidation_flush_absorption_15m` | 15m | 4 | 220 | -1,23% | -3,69% | 0 bps | 1/4 | 60% | 0,064 | +0,012 (0,49) | rechazada |
| 3 | `squeeze_breakout_volume_expansion_15m` | 15m | 4 | 142 | +0,42% | +1,28% | 1,8 bps | 2/4 | 88% | 0,338 | +0,052 (1,65) | rechazada |
| 4 | `price_flow_divergence_extreme_15m` | 15m | 4 | 121 | -0,64% | -1,93% | 0 bps | 1/4 | 60% | 0,063 | -0,021 (-0,59) | rechazada |
| 5 | `kalman_trend_initiation_volume_15m` | 15m | 4 | 121 | -0,68% | -2,05% | 0 bps | 1/4 | 67% | 0,085 | -0,074 (-2,14) | rechazada |
| 6 | `vwap_stretch_deceleration_15m` | 15m | 4 | 529 | -7,78% | -21,84% | 0 bps | 0/4 | 15% | 0,000 | -0,089 (-3,88) | rechazada |
| 7 | `funding_window_crowding_fade_15m` | 15m | 4 | 250 | -1,16% | -3,49% | 0 bps | 1/4 | 56% | 0,000 | -0,031 (-1,02) | rechazada |
| 8 | `price_flow_alignment_trend_15m` | 15m | 4 | 249 | -0,96% | -2,89% | 0 bps | 2/4 | 67% | 0,000 | +0,001 (0,03) | rechazada |
| 9 | `breakout_volume_expansion_1h` | 1h | 10 | 242 | -1,12% | -1,36% | 0 bps | 3/10 | 42% | 0,008 | -0,055 (-1,29) | rechazada |
| 10 | `flow_persistence_1h` | 1h | 10 | 587 | -1,83% | -2,22% | 0,15 bps | 4/10 | 75% | 0,005 | +0,071 (2,09) | rechazada |
| 11 | `marubozu_volume_continuation_1h` | 1h | 10 | 184 | -0,22% | -0,27% | 0,70 bps | 5/10 | 76% | 0,017 | +0,080 (3,10) | rechazada |
| 12 | `climax_reversal_1h` | 1h | 10 | 218 | -12,76% | -15,30% | 0 bps | 2/10 | 0% | 0,000 | +0,072 (2,89) | rechazada |
| 13 | `flow_persistence_4h` | 4h | 10 | 163 | +1,06% | +1,29% | 2,47 bps | 5/10 | 68% | 0,240 | -0,071 (-1,39) | rechazada |
| 14 | `tsmom_volume_confirmed_4h` | 4h | 10 | 143 | +1,91% | +2,33% | 4,33 bps | 5/10 | 57% | 0,298 | -0,053 (-1,11) | rechazada |
| 15 | `breakout_volume_expansion_4h` | 4h | 10 | 102 | -4,12% | -4,99% | 0 bps | 3/10 | 15% | 0,002 | -0,036 (-0,76) | rechazada |
| 16 | `kalman_trend_initiation_volume_1h` | 1h | 10 | 108 | +1,30% | +1,58% | 4,18 bps | 6/10 | 64% | 0,002 | +0,082 (2,30) | rechazada |
| 17 | `kalman_trend_initiation_volume_1h_3y` | 1h | 30 | 340 | +0,07% | +0,03% | 1,07 bps | 14/30 | 48% | 0,000 | +0,117 (6,38) | rechazada |
| 18 | `tsmom_volume_confirmed_4h_3y` | 4h | 30 | 457 | -11,39% | -4,79% | 0 bps | 12/30 | 4% | 0,000 | n/d | rechazada |
| 19 | `flow_persistence_4h_3y` | 4h | 30 | 466 | +9,58% | +3,78% | 4,76 bps | 16/30 | 87% | 0,067 | +0,008 (p 0,78) | rechazada |
| 20 | `marubozu_volume_continuation_1h_3y` | 1h | 30 | 602 | +11,67% | +4,58% | 4,97 bps | 18/30 | 99% | 0,000 | n/d | inconclusa |
| 21 | `asia_range_london_breakout_1h` | 1h | 30 | 264 | -4,70% | -1,93% | 0 bps | 11/30 | 24% | 0,000 | +0,101 (3,20) | rechazada |
| 22 | `ticket_size_flow_continuation_1h` | 1h | 30 | 263 | +3,20% | +1,28% | 3,72 bps | 18/30 | 80% | 0,000 | +0,014 (0,79) | rechazada |
| 23 | `failed_breakout_spring_upthrust_1h` | 1h | 30 | 432 | +9,94% | +3,92% | 5,46 bps | 18/30 | 98% | 0,000 | +0,009 (0,46) | inconclusa |
| 24 | `thin_volume_move_fade_1h` | 1h | 30 | 257 | -3,77% | -1,54% | 0 bps | 14/30 | 40% | 0,000 | +0,024 (1,36) | rechazada |
| 25 | `garch_calm_shock_continuation_1h` | 1h | 30 | 162 | +6,70% | +2,66% | 8,91 bps | 18/30 | 96% | 0,000 | +0,051 (3,25) | inconclusa |
| 26 | `round_number_fresh_break_1h` | 1h | 30 | 292 | -3,23% | -1,32% | 0 bps | 14/30 | 30% | 0,000 | +0,087 (4,38) | rechazada |
| 27 | `kalman_gap_calm_reversion_1h` | 1h | 30 | 128 | +6,48% | +2,58% | 10,86 bps | 15/30 | 92% | 0,000 | +0,060 (3,08) | rechazada |
| 28 | `hmm_stress_onset_continuation_1h` | 1h | 30 | 226 | +3,38% | +1,36% | 4,30 bps | 18/30 | 94% | 0,000 | +0,049 (3,46) | rechazada |

- **TF** es la temporalidad de las barras. **Ventanas** son las ventanas de validación de 30 días: 4 son 120 días, 10 son 300 días y 30 son 900 días.
- **Neto** es el retorno neto de costos compuesto sobre todas las ventanas.
- **Rentabilidad anual** proyecta el neto a un año con `(1 + neto)^(365 / días de validación) - 1`, es decir, repitiendo el mismo ritmo de crecimiento compuesto. Con 4 ventanas (120 días) la proyección multiplica el ruido por más de tres; las de 30 ventanas son las más fiables. Mantiene todos los supuestos de costos y simulación del Anexo A.
- **Break-even** es el costo máximo por lado, en bps, con el que el neto sigue siendo positivo.
- **Folds +** cuenta las ventanas de validación con retorno estrictamente positivo (las ventanas sin operaciones no cuentan; la 25 y la 27 tienen 2 cada una).
- **Aleatorio** es el percentil de la estrategia entre 200 sorteos de la misma señal con timing aleatorio.
- **DSR** es el Deflated Sharpe con los trials registrados en ese momento (en las estrategias 21 a 28 eran 21 a 28 los backtests registrados sobre BTCUSDT).
- **IC (t)** es el IC de rangos del ridge de línea base (diagnóstico de señal con intervalo HAC). `n/d` indica que el valor no está recogido en este documento.
- En las estrategias 21 a 28 (ronda 4, estrategias nuevas sobre los 3 años completos) el neto de las primeras 20 ventanas y el de las últimas 10 son, respectivamente: 21, -1,17% y -3,57%; 22, +1,45% y +1,72%; 23, +7,78% y +2,00%; 24, +0,01% y -3,77%; 25, +3,79% y +2,81%; 26, -2,42% y -0,83%; 27, +6,19% y +0,28%; 28, +7,33% y -3,68%. Las 30 ventanas son las mismas que usaron las estrategias 17 a 20; las 10 últimas ya las habían visto las rondas 2 y 3.
- En las estrategias 17 a 20 (re-test de ~3 años con las reglas de 14, 16, 10 y 11) el neto de las primeras 20 ventanas, que ninguna estrategia del workspace había visto, y el de las últimas 10 son, respectivamente: 17, -1,20% y +1,29%; 18, -13,07% y +1,90%; 19, +8,41% y +1,06%; 20, +11,93% y -0,22%.

## 2. Detalle de las estrategias

Todas operan BTCUSDT perpetuo (Binance USD-M) y salen con stop de 2 ATR y objetivo de 3 ATR, más un tiempo máximo de permanencia propio de cada regla. El identificador `run` permite ubicar cada resultado en el registro del experimento.

### 1. `trend_pullback_dry_volume_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Continuación de tendencia tras un retroceso: pendiente de la EMA de 24 barras de al menos 1 ATR, retroceso de al menos 1 ATR desde el extremo de 24 barras con dos cierres consecutivos en contra, volumen que se contrae durante el retroceso y barra de reanudación con volumen y flujo agresor a favor. Con los parámetros fijados genera 3 entradas en las ventanas de validación, una señal cada ~40 días: demasiado rara para validarse.
- **Run:** 6ae5a1c7b1ba

### 2. `liquidation_flush_absorption_15m`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 15m
- **Descripción:** Contratendencia tras un barrido: movimiento de 4 barras de al menos 1,5 ATR, flujo agresor z de al menos 1 en contra, clímax de volumen y suavizado del flujo en la última barra.
- **Run:** 76aee2d2dc18

### 3. `squeeze_breakout_volume_expansion_15m`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 15m
- **Descripción:** Ruptura tras compresión de rango: rango reciente de 4 barras de a lo sumo 0,9 del de 48, cierre más allá del extremo de 32 barras y volumen de al menos 1,5 veces el de 48 barras.
- **Run:** 46079529e327

### 4. `price_flow_divergence_extreme_15m`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 15m
- **Descripción:** Divergencia precio-volumen (Murphy): cierre en el extremo de 32 barras con flujo agresor acumulado de 16 barras de signo contrario; operación contratendencia.
- **Run:** c8830ca7c4cb

### 5. `kalman_trend_initiation_volume_15m`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 15m
- **Descripción:** Inicio de tendencia medido con la pendiente filtrada de un filtro de Kalman (nivel local con tendencia lineal, solo filtrado, ruido declarado) que cruza 0,4 bps por barra, con volumen de participación de al menos 0,8.
- **Run:** e8091c20030b

### 6. `vwap_stretch_deceleration_15m`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 15m
- **Descripción:** Reversión al VWAP de 96 barras: cierre a 1,5 ATR o más del VWAP, desaceleración de la variación de 2 barras y volumen sin expansión.
- **Run:** ee55f0d61fe5

### 7. `funding_window_crowding_fade_15m`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 15m
- **Descripción:** Contratendencia una hora antes de la liquidación del funding de 8 horas (00:00, 08:00 y 16:00 UTC) cuando la variación de las últimas 8 horas es de al menos 1 ATR con flujo en el mismo sentido. El efecto real del funding no se pudo probar porque el motor no lo modela.
- **Run:** f4d649aa2eb8

### 8. `price_flow_alignment_trend_15m`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 15m
- **Descripción:** Continuación cuando coinciden movimiento de 16 barras de al menos 1 ATR, flujo agresor de al menos 0,05 en el mismo sentido y volumen de participación de al menos 1.
- **Run:** 5e392beddd6e

### 9. `breakout_volume_expansion_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Ruptura: cierre más allá del extremo de 24 barras con volumen de al menos 1,5 veces el de las 24 anteriores, sin el filtro de compresión de la estrategia 3.
- **Run:** 3d62549b6b48

### 10. `flow_persistence_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Persistencia del flujo agresor: z de las últimas 6 barras frente a 168 de al menos 1 y creciente; continuación en el mismo sentido.
- **Run:** d44401ed5e6e

### 11. `marubozu_volume_continuation_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Vela de cuerpo completo: rango de al menos 1,5 ATR, cierre en el 15% extremo del rango y volumen de al menos 1,5 veces el de las 24 barras anteriores; continuación.
- **Run:** 6b673f45113e

### 12. `climax_reversal_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Clímax de volumen tras al menos dos cierres consecutivos con la vela cerrando en la mitad contraria; reversión.
- **Run:** 8c85b410d649

### 13. `flow_persistence_4h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 4h
- **Descripción:** La misma regla de persistencia del flujo agresor que la estrategia 10, aplicada a barras de 4h.
- **Run:** 29abbb16f7bd

### 14. `tsmom_volume_confirmed_4h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 4h
- **Descripción:** Momentum de series de tiempo: movimiento de 6 barras de al menos 1 ATR (como evento) con volumen de 3 barras frente a 24 de al menos 0,8; continuación.
- **Run:** c5add3e2588f

### 15. `breakout_volume_expansion_4h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 4h
- **Descripción:** La ruptura con expansión de volumen de la estrategia 9 en 4h, con ventana de 12 barras y razón de volumen de 1,2.
- **Run:** e28155945201

### 16. `kalman_trend_initiation_volume_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** El mismo filtro de Kalman de la estrategia 5, con los parámetros que se fijaron antes de escalarlo a 15m: pendiente filtrada de 3 bps por barra y volumen de 3 barras contra 48 de al menos 1.
- **Run:** 3159a70db954

### 17. `kalman_trend_initiation_volume_1h_3y`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Re-test de la estrategia 16 con ~3 años de historia (30 ventanas). Reglas, parámetros y `features.py` idénticos byte a byte.
- **Run:** b8a52f025d69

### 18. `tsmom_volume_confirmed_4h_3y`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 4h
- **Descripción:** Re-test de la estrategia 14 (momentum de un día con filtro de volumen) con ~3 años de historia (30 ventanas). Reglas, parámetros y `features.py` idénticos byte a byte.
- **Run:** 7e04f8806201

### 19. `flow_persistence_4h_3y`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 4h
- **Descripción:** Re-test de la estrategia 13 (persistencia del flujo agresor) con ~3 años de historia (30 ventanas). Reglas, parámetros y `features.py` idénticos byte a byte.
- **Run:** 55105bac1251

### 20. `marubozu_volume_continuation_1h_3y`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Re-test de la estrategia 11 (vela marubozu con volumen, continuación) con ~3 años de historia (30 ventanas). Reglas, parámetros y `features.py` idénticos byte a byte.
- **Run:** 405e0596b09d

### 21. `asia_range_london_breakout_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Ruptura del rango de la sesión asiática (00:00 a 08:00 UTC) en las cuatro primeras horas de Londres: cierre de las 09:00 a 12:00 UTC más allá del máximo o mínimo asiático con volumen de al menos 1,5 veces la media horaria asiática; continuación, una operación al día como máximo.
- **Run:** 365a18892daf

### 22. `ticket_size_flow_continuation_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Huella de flujo informado por el tamaño del ticket: notional medio por operación de las últimas 3 barras al menos 1,2 veces el de las 168 anteriores y desequilibrio del flujo agresor de 3 barras de al menos 0,10 en un lado; continuación en el sentido del flujo. Usa el recuento de operaciones (`n_trades`), un campo que ninguna estrategia anterior usaba.
- **Run:** 8b28996a651e

### 23. `failed_breakout_spring_upthrust_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Ruptura fallida (spring y upthrust de Wyckoff): la barra perfora el mínimo (o máximo) de las 48 barras anteriores, cierra de vuelta dentro del rango, en la mitad que rechaza, con volumen de al menos 1,5 veces el de las 24 anteriores; se opera la reversión.
- **Run:** e9cc4da9b2f2

### 24. `thin_volume_move_fade_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Regla de volumen de Murphy: movimiento acumulado de 6 barras de al menos 2 ATR con volumen medio de esas barras de a lo sumo 0,85 veces el de las 48 anteriores; se opera en contra del movimiento.
- **Run:** c2356174f66f

### 25. `garch_calm_shock_continuation_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Shock de información desde un régimen calmo: retorno horario estandarizado por la volatilidad de un GARCH(1,1) congelado (parámetros ajustados con datos anteriores a la primera ventana de validación) de al menos 3 unidades, con pronóstico de volatilidad en o bajo su mediana semanal y volumen de al menos 1,5 veces el de las 24 barras anteriores; continuación.
- **Run:** dce3b75e4fa9

### 26. `round_number_fresh_break_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Ruptura de un nivel psicológico: cierre a menos de 1 ATR más allá de un múltiplo de 2.500 USD tras 12 cierres al otro lado, con volumen de al menos 1,5 veces el de las 24 anteriores; continuación.
- **Run:** e023778f19e9

### 27. `kalman_gap_calm_reversion_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Reversión al nivel filtrado: distancia del precio al nivel de un filtro de Kalman (tendencia lineal local, solo filtrado) de al menos 1,5 unidades de volatilidad GARCH, en régimen calmo y con volumen sin expansión; se opera hacia el nivel filtrado.
- **Run:** ac5b1ce5296f

### 28. `hmm_stress_onset_continuation_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Cambio de régimen medido con un HMM gaussiano de 2 estados congelado: la probabilidad filtrada de estrés sube a 0,8 o más tras 12 barras con probabilidad de 0,4 o menos, con volumen de al menos 1,5 veces el de las 24 anteriores; continuación en el sentido de la barra de inicio. Es una comprobación de robustez declarada de la 25, no evidencia independiente.
- **Run:** cbc5b8f7b7f7

## 3. Conclusiones

### 3.1 Veredicto

Ninguna de las 28 estrategias cumple los siete criterios de rentabilidad. Tres quedaron **inconclusas** con neto positivo y 6 de 7 criterios (la 20, la 23 y la 25); las tres fallan solo el Deflated Sharpe. La 1 también figura como inconclusa, pero no generó trades suficientes para evaluarse. Las demás con neto positivo fueron rechazadas.

### 3.2 Mejores estrategias encontradas

| # | Estrategia | TF | Neto | Rentabilidad anual | Estado | Qué dicen las pruebas |
|---|---|---|---|---|---|---|
| 25 | `garch_calm_shock_continuation_1h` | 1h | +6,70% | +2,66% | **inconclusa** | Pasa 6 de 7; solo falla el Deflated Sharpe. 162 trades, 18/30 ventanas positivas (el mínimo), break-even de 8,91 bps (el segundo mayor del workspace), supera al 96% de los sorteos, Sharpe de 0,89 y IC del ridge significativo (+0,051, t 3,25). Ambas mitades de la muestra son positivas (+3,79% y +2,81%). |
| 23 | `failed_breakout_spring_upthrust_1h` | 1h | +9,94% | +3,92% | **inconclusa** | Pasa 6 de 7; solo falla el Deflated Sharpe. 432 trades, 18/30 ventanas positivas (el mínimo), break-even de 5,46 bps, supera al 98% de los sorteos, Sharpe de 0,88. IC del ridge nulo (+0,009, t 0,46). Ambas mitades positivas (+7,78% y +2,00%), con la ganancia concentrada en las primeras 20 ventanas. |
| 20 | `marubozu_volume_continuation_1h_3y` | 1h | +11,67% | +4,58% | **inconclusa** | Pasa 6 de 7; solo falla el Deflated Sharpe. 602 trades, 18/30 ventanas positivas, supera al 99% de los sorteos, Sharpe de 0,88. Toda la ganancia viene de las primeras 20 ventanas (+11,93%); las últimas 10 quedan planas (-0,22%). |

Otras estrategias con neto positivo, todas **rechazadas**:

| # | Estrategia | Neto | Rentabilidad anual | Por qué no sirve |
|---|---|---|---|---|
| 28 | `hmm_stress_onset_continuation_1h` | +3,38% | +1,36% | Falla el aleatorio (94%, se exige 95%) y el Deflated Sharpe; las últimas 10 ventanas pierden (-3,68%). Es la comprobación de robustez de la 25 y sale más débil. |
| 27 | `kalman_gap_calm_reversion_1h` | +6,48% | +2,58% | Mayor margen de costos del workspace (10,86 bps), pero solo 15/30 ventanas positivas, supera al 92% de los sorteos y 128 trades; las últimas 10 ventanas quedan planas (+0,28%). |
| 19 | `flow_persistence_4h_3y` | +9,58% | +3,78% | Neto positivo con break-even de 4,76 bps, pero 16/30 ventanas positivas (53%, se exige 60%), supera solo al 87% de los sorteos, DSR de 0,067 e IC del ridge nulo. |
| 14 | `tsmom_volume_confirmed_4h` | +1,91% | +2,33% | El re-test de ~3 años (18) dio -11,39%; el resultado con 10 ventanas fue azar. |
| 22 | `ticket_size_flow_continuation_1h` | +3,20% | +1,28% | IC nulo (+0,014, t 0,79) y supera solo al 80% de los sorteos: no se distingue de la mecánica de las barreras. |
| 16 | `kalman_trend_initiation_volume_1h` | +1,30% | +1,58% | El re-test de ~3 años (17) dio +0,07%, con -1,20% en las 20 ventanas inéditas y break-even de 1,07 bps. |
| 13 | `flow_persistence_4h` | +1,06% | +1,29% | Es la versión de 10 ventanas de la 19, con la misma regla; supera solo al 68% de los sorteos. |
| 3 | `squeeze_breakout_volume_expansion_15m` | +0,42% | +1,28% | Break-even de 1,8x, menor que el 2x exigido, con solo 4 ventanas. |
| 17 | `kalman_trend_initiation_volume_1h_3y` | +0,07% | +0,03% | Neto prácticamente nulo y supera al 48% de los sorteos. |

### 3.3 Lectura de las mejores candidatas

Ninguna de las tres inconclusas demuestra un edge operable (detalle de la 20 en el [Anexo B](#anexo-b-la-candidata-más-fuerte-marubozu_volume_continuation_1h_3y) y de la 23 y la 25 en el [Anexo B2](#anexo-b2-revisión-independiente-de-las-candidatas-23-y-25)):

- **Rentabilidad modesta.** Entre +2,7% y +4,6% anual con un riesgo del 1% por operación y el tope de concentración del 25%, que reduce el riesgo efectivo a una fracción de ese 1%.
- **Costos.** La 25 es la que más margen tiene: gana unos 18 a 24 bps brutos por ida y vuelta y sigue positiva con un half spread de 5 bps (+2,96%); se anula con 10 bps (-0,74%). La 23 y la 20 ganan unos 9 a 11 bps brutos y se anulan con un half spread de 5 bps. El spread real del instrumento en el broker no se ha medido, y se aplica en la barra siguiente a un evento de volumen alto, cuando los spreads son más anchos.
- **Muestra.** El Sharpe de ~0,9 en ~2,5 años tiene un error estándar de ~0,6: con ningún número de trials llega a un Deflated Sharpe de 0,95. 18 de 30 ventanas positivas no se distingue de una moneda (p binomial ≈ 0,18) y las tres están justo en el mínimo del 60%.
- **Búsqueda.** El motor cuenta 28 trials sobre las mismas 900 días de validación; la búsqueda real es mayor. Un estadístico t por operación de ~1,6 a 1,7 es lo que alcanza la mejor de ~27 estrategias de puro ruido.

### 3.4 Hallazgos transversales

1. **Los casi aciertos con poca historia eran suerte.** `kalman_trend_initiation_volume_1h` y `tsmom_volume_confirmed_4h` parecían prometedores con 10 ventanas y se desvanecieron al probar ~3 años.
2. **La mayoría de las reglas contratendencia no tuvo ventaja bruta** (`liquidation_flush_absorption_15m`, `price_flow_divergence_extreme_15m`, `vwap_stretch_deceleration_15m`, `funding_window_crowding_fade_15m`, `climax_reversal_1h`, `thin_volume_move_fade_1h`). La que sí tuvo bruto positivo es `failed_breakout_spring_upthrust_1h`, que no se apoya en un movimiento estirado sino en un nivel rechazado dentro de la misma barra; y `kalman_gap_calm_reversion_1h`, que solo opera en régimen calmo.
3. **Los costos pesan más cuanto más corto es el cadence.** Pasar la misma regla de flujo de 1h a 4h convirtió un resultado de -1,83% en +1,06%.
4. **Un IC significativo no garantiza una estrategia, y uno nulo no la descarta.** `round_number_fresh_break_1h` tuvo el IC más alto de la ronda 4 (+0,087, t 4,38, inflado por features en dólares no estacionarias) y un bruto negativo; `failed_breakout_spring_upthrust_1h` tuvo un IC nulo y +9,94%. El IC se mide en todas las horas; las reglas operan un 1 a 3% de ellas con salidas fijas.
5. **Lo que dio neto positivo en la ronda 4 son eventos extremos con volumen y régimen.** Las reglas con neto positivo y bruto sólido (23, 25 y 27, más la 28 con menor margen) operan barras extremas con volumen alto. Junto con la 20 (marubozu), reglas con mecanismos distintos dan resultados parecidos sobre las mismas 900 días, lo que sugiere que el factor común (el evento de volumen y la mecánica de las barreras) hace el trabajo y la dirección poco. Un control con la dirección invertida sobre los mismos disparos lo decidiría y no se ha hecho.
6. **Estandarizar por un modelo de volatilidad mejoró el margen de costos, no la significación.** La 25 (GARCH) y la 27 (Kalman más GARCH) tienen los mayores break-even del workspace (8,91 y 10,86 bps), pero también las muestras más pequeñas (162 y 128 trades) y operaciones agrupadas. El HMM (28) no mejoró a la regla de GARCH.
7. **El Deflated Sharpe de 0,95 es muy exigente para estas muestras.** Ninguna estrategia estuvo cerca; con un Sharpe de ~0,9 en 2,5 años no se alcanza con ningún número de trials. Bajar el umbral a 0,80 o 0,90 no cambiaría ningún veredicto.

## Anexo A. Cómo se evaluó

| Elemento | Valor |
|---|---|
| Activo y fuente | BTCUSDT perpetuo, Binance `aggTrades` (volumen real y lado agresor), 2023-10-01 a 2026-12-10 |
| Holdout sellado | 2026-10-26 a 2026-12-10: no se leyó nunca |
| Validación | Walk-forward con entrenamiento de 60 días y ventanas de validación de 30 días, purga igual al horizonte de la etiqueta |
| Ronda 1 (8 estrategias, 15m) | 4 ventanas (120 días), datos desde 2026-04-01 |
| Ronda 2 (8 estrategias, 1h y 4h) | 10 ventanas (300 días), datos desde 2025-10-01 |
| Ronda 3 (4 re-tests, ~3 años) | 30 ventanas (900 días, 2024-05-09 a 2026-10-25), datos desde 2023-10-01 |
| Ronda 4 (8 estrategias nuevas, 1h) | Mismas 30 ventanas y datos desde 2023-10-01. Los parámetros congelados del GARCH(1,1) y del HMM se ajustaron con datos anteriores a 2024-05-09 (antes de la primera ventana de validación de todos los folds) |
| Cuenta simulada | 10.000 USD, riesgo del 1% por operación, tope de concentración del 25% del capital, apalancamiento 10 |
| Salidas (iguales para todas) | Stop de 2 ATR y objetivo de 3 ATR, más un tiempo máximo de permanencia propio de cada regla |
| Ejecución | Orden en la apertura de la barra siguiente; si una barra toca stop y objetivo, gana el stop |
| Costos | Comisión 0 y half spread de 1,0 bps por fill (supuesto: un broker que cobra solo spread); barrido de 0 a 50 bps |
| Fuera del modelo | Funding y swaps; los objetivos se llenan al tocarse sin costo (favorece el resultado) |

**Criterios de rentabilidad** (valores por defecto del plugin, fijados antes de correr y sin cambios): retorno neto positivo; al menos 100 trades; al menos 60% de las ventanas positivas; break-even de costos de al menos 2x el supuesto; Deflated Sharpe de al menos 0,95 con los trials acumulados; drawdown bajo el primer nivel de la escalera de riesgo; y superar al 95% de los sorteos de la misma señal con timing aleatorio y las mismas salidas.

Todas las reglas usan volumen de forma explícita y construyen sus señales con progresiones sobre una ventana declarada (variaciones acumuladas, pendientes, conteos de secuencia, razones de volumen), no con niveles de una sola barra.

Las reglas, los parámetros y `features.py` de la ronda 3 son idénticos byte a byte a los de la ronda 2. Sus 20 primeras ventanas (anteriores a 2025-12-31) no las había visto ninguna estrategia del workspace; las 10 últimas ya se habían usado.

## Anexo B. La candidata más fuerte: `marubozu_volume_continuation_1h_3y`

Estado: **inconclusa**. Los números no demuestran un edge operable.

- **Sin look-ahead.** Se revisaron la lógica aproximada de barreras en `signals`, el timing (decisión al cierre, ejecución a la apertura siguiente, stop primero, ATR de la barra anterior) y la purga. No hay fuga de información, y el holdout sigue sellado. La revisión la hicieron un agente de sesgos y otro de interpretación de resultados.
- **Costos: el punto decisivo.** El bruto es de unos 9 a 11 bps por ida y vuelta, del mismo tamaño que el break-even. Con un half spread real de 5 bps o más el resultado se anula (a 5 bps: -0,04%; a 10 bps: -14,4%). Los objetivos no pagan costo y el funding no está modelado. El spread real del instrumento en el broker no se ha medido.
- **Régimen.** Toda la ganancia viene de las primeras 20 ventanas (+11,93%, 13 de 20 positivas); las últimas 10 quedan planas (-0,22%). Con 10 ventanas no se distingue ruido de decaimiento.
- **Deflated Sharpe.** El motor reúne todas las pruebas registradas sobre el símbolo, de 15m, 1h y 4h, lo que infla la penalización. Aun así, incluso con un solo trial la probabilidad de Sharpe positivo es de ~0,92: un Sharpe de 0,88 en ~2,5 años no alcanza 0,95 con ningún número de trials. El 0,000 indica que la muestra es corta, no que la probabilidad de un edge real sea cero.
- **Muestra.** El error estándar del Sharpe es ~0,6; 18 de 30 ventanas positivas no se distingue de una moneda (p binomial ≈ 0,18). Las 30 ventanas son cortes de una regla fija, no 30 confirmaciones independientes.
- **Control aleatorio.** Conserva la mezcla de lados, los tiempos de permanencia y las salidas, pero entra en periodos más calmados que la señal, así que no aísla la señal de la mecánica de las barreras tras un pico de volatilidad ni de la deriva del lado largo.
- **Búsqueda.** El motor cuenta 20 trials; la búsqueda real es mayor (parámetros elegidos mirando conteos de entradas, estrategias diseñadas y no corridas, y la decisión de re-testear esta tras un resultado nulo).

## Anexo B2. Revisión independiente de las candidatas 23 y 25

Estado: **inconclusas**. Las revisó un agente de sesgos y otro de interpretación de resultados, sin acceso al holdout.

- **Sin look-ahead ni fuga.** Los extremos previos, las bases de volumen y las ventanas móviles excluyen la barra actual o usan solo filas anteriores; el disparo se lee al cierre y se ejecuta en la apertura siguiente; los parámetros del GARCH se ajustaron antes de la primera ventana de validación. El holdout sigue sellado.
- **Pruebas múltiples.** 27 y 28 backtests registrados sobre las mismas 900 días; la búsqueda real es mayor (rejillas de conteo de entradas, estrategias diseñadas antes, constantes heredadas de rondas anteriores). El estadístico t por operación (~1,6 a 1,7 aproximado, menor si se agrupan operaciones) es el que alcanza la mejor de ~27 estrategias de ruido.
- **Ventanas.** 18 de 30 es exactamente el mínimo; una ventana que cambie de signo hace fallar el criterio. Dividir en 20 y 10 ventanas es un chequeo de estabilidad sobre una sola pasada de datos, no una prueba fuera de muestra.
- **Control aleatorio.** El nulo no está centrado en cero (las medianas de los sorteos pierden más que el costo: -1,70% en la 25 y -5,54% en la 23); el percentil tiene un error estándar de ~1,4 puntos con 200 sorteos, así que el 96% de la 25 pasa por ~1 error estándar; y el control no separa la dirección de "operar tras un evento de volumen alto".
- **Costos.** Bien aplicados en el motor, pero con un half spread plano de 1 bps en la barra siguiente a un evento extremo, objetivos sin costo y sin funding. Con costos de ejecución completos los break-even bajarían hasta un 15%.
- **Detalles menores.** Un disparo del mismo sentido en la barra t+12 se acepta y alarga la posición más de 12 barras; es posible reentrar tras un stop del motor que la caminata aproximada de barreras no vio (un par de operaciones). Ambos son causales y pequeños.
- **Prueba más informativa pendiente.** La regla congelada sobre datos nuevos (meses nuevos u otro perpetuo líquido), con el número de trials declarado de antemano y un spread medido; antes, el reparto largos/cortos y un control con la dirección invertida sobre los mismos disparos.

## Anexo C. Limitaciones

- Un solo activo y unos 3 años de historia, con un régimen concreto. Las 28 estrategias comparten las mismas ventanas de validación.
- Los parámetros congelados del GARCH y del HMM se ajustaron con datos de 2023-10 a 2024-05 y se aplican durante 2,5 años: pueden estar desactualizados. Los priores del filtro de Kalman se declaran, no se estiman.
- Costos: comisión cero y half spread de 1 bps son supuestos; el spread real del instrumento no está medido. No se modela funding ni swaps.
- Los objetivos se llenan al tocarse sin costo ni cola, lo que favorece los resultados.
- Los retornos por ventana se componen desde un capital reiniciado (10.000 USD); no son una única curva de capital continua, y el drawdown reportado es el peor dentro de una ventana. La rentabilidad anual de la sección 1 extrapola ese retorno compuesto y no es una rentabilidad observada de 12 meses.
- El tope de concentración del 25% limita el tamaño real: el riesgo efectivo por operación es bastante menor que el 1% nominal.
- Las ventanas del re-test de 3 años se solapan en un tercio con las de la ronda 2, y las 20 ventanas inéditas lo son solo para cada estrategia concreta que se re-testeó.
- Los parámetros de algunas reglas (ventanas y umbrales) se eligieron mirando solo cuántas entradas producían, sin retornos, para alcanzar el mínimo de 100 trades; está declarado en cada `strategy.md`.

## Anexo D. Pendientes

- Medir el spread real del instrumento en el broker y repetir el barrido de costos; incluir funding o swaps.
- Dividir el PnL entre largos y cortos y hacer un control con la dirección invertida sobre los mismos disparos.
- Para las candidatas 20, 23 y 25: reparto largos/cortos, control con la dirección invertida y la regla congelada en datos nuevos con el número de trials declarado antes (ver Anexo B2).
- Probar la regla congelada en otro activo líquido (por ejemplo ETHUSDT, ya viable con velas de 1 minuto) o en meses nuevos, con el número de trials declarado de antemano.
- El holdout (46 días, unos 30 trades) solo se ofrecería con el pipeline congelado y si se pide; tiene muy poco poder estadístico.
