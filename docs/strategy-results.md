# Resultados del descubrimiento de estrategias

Resumen de las 44 estrategias evaluadas hasta el 2026-12-16 con el flujo `/trading:discover` del plugin, sobre BTCUSDT y LINKUSDT perpetuos (Binance USD-M) y oro OTC XAUUSDc (Dukascopy 1m). Es investigación y simulación, no una recomendación de inversión. **Ninguna estrategia cumplió los criterios de rentabilidad.** En BTC/LINK tres quedaron inconclusas con 6 de 7 criterios (20, 23 y 25) y todas fallan el mismo: el Deflated Sharpe; la ronda LINKUSDT (29 a 36) no añadió ninguna rentable. En la ronda nueva de oro (37 a 44, 900 días de validación) la mejor, la 44 (`gold_hma_trend_volume_4h`), queda **inconclusa con 6 de 7 criterios**: +8,06% neto, 214 trades, 22/30 ventanas positivas, break-even 10,4x, percentil aleatorio 98%, pero Deflated Sharpe 0,940 < 0,95; la 40 (`gold_rolling_vwap_trend_4h`) pasa 5 de 7 (+10,86% neto, 19/30 ventanas, DSR 0,881, aleatorio 88%). Ninguna es rentable según los criterios.

Los experimentos completos (reglas, features, tests, conclusiones y registro de ejecuciones) viven en los workspaces locales de investigación: `C:\trading-lab\experiments\<nombre>` para las estrategias 1 a 28 y `C:\Users\franc\OneDrive\Escritorio\Proyectos\Trading\trading-lab\experiments\<nombre>` para las estrategias 29 a 44. No están en este repositorio. Este documento recoge sus cifras y conclusiones. La metodología de evaluación y los criterios de rentabilidad están en el [Anexo A](#anexo-a-cómo-se-evaluó).

## 1. Resultados de las 44 estrategias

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

| 29 | `adx_daily_trend_continuation_4h` | 4h | 6 | 68 | -6,53% | -11,07% | 0 bps | 1/6 | 11% | 0,000 | +0,055 (1,36) | inconclusa |
| 30 | `aroon_daily_trend_onset_4h` | 4h | 6 | 115 | -4,39% | -7,51% | 0 bps | 3/6 | 20% | 0,000 | +0,159 (2,82) | rechazada |
| 31 | `obv_range_accumulation_4h` | 4h | 6 | 98 | -1,69% | -2,92% | 1,83 bps | 2/6 | 36% | 0,001 | +0,079 (1,26) | inconclusa |
| 32 | `stochastic_daily_momentum_sync_4h` | 4h | 6 | 110 | +2,03% | +3,55% | 10,13 bps | 4/6 | 85% | 0,026 | +0,142 (2,94) | inconclusa |
| 33 | `elder_force_index_trend_4h` | 4h | 6 | 103 | -9,09% | -15,26% | 0 bps | 2/6 | 7% | 0,000 | +0,056 (0,92) | rechazada |
| 34 | `emv_trend_ease_4h` | 4h | 6 | 106 | -2,25% | -3,88% | 2,41 bps | 2/6 | 39% | 0,000 | +0,074 (1,48) | rechazada |
| 35 | `psar_daily_trend_volume_4h` | 4h | 6 | 101 | -10,92% | -18,21% | 0 bps | 2/6 | 2% | 0,000 | +0,014 (0,48) | rechazada |
| 36 | `mfi_daily_flow_regime_4h` | 4h | 6 | 108 | -10,45% | -17,46% | 0 bps | 1/6 | 4% | 0,000 | +0,119 (3,31) | rechazada |
| 37 | `gold_regression_trend_volume_4h` | 4h | 30 | 161 | -1,24% | -0,51% | 0 bps | 11/30 | 5% | 0,269 | -0,011 (-0,35) | rechazada |
| 38 | `gold_rsi_pullback_uptrend_1h` | 1h | 30 | 208 | -1,27% | -0,52% | 0 bps | 9/30 | 14% | 0,114 | -0,123 (-5,64) | rechazada |
| 39 | `gold_keltner_breakout_trend_4h` | 4h | 30 | 163 | +5,99% | +2,39% | 10,31 bps (10,3x) | 17/30 | 74% | 0,862 | +0,022 (0,72) | inconclusa |
| 40 | `gold_rolling_vwap_trend_4h` | 4h | 30 | 246 | +10,86% | +4,27% | 12,30 bps (12,3x) | 19/30 | 88% | 0,881 | +0,038 (0,93) | inconclusa |
| 41 | `gold_bollinger_dollar_driver_4h` | 4h | 30 | 157 | +4,07% | +1,63% | 8,45 bps (8,5x) | 15/30 | 55% | 0,310 | +0,024 (0,65) | inconclusa |
| 42 | `gold_ichimoku_cloud_trend_4h` | 4h | 30 | 237 | +7,64% | +3,03% | 10,10 bps (10,1x) | 16/30 | 52% | 0,659 | +0,069 (1,93) | inconclusa |
| 43 | `gold_bollinger_rebound_reversion_4h` | 4h | 30 | 166 | +2,37% | +0,96% | 4,49 bps (4,5x) | 18/30 | 84% | 0,085 | +0,000 (0,01) | inconclusa |
| 44 | `gold_hma_trend_volume_4h` | 4h | 30 | 214 | +8,06% | +3,19% | 10,41 bps (10,4x) | 22/30 | 98% | 0,940 | +0,074 (2,30) | inconclusa |

- **TF** es la temporalidad de las barras. **Ventanas** son las ventanas de validación: en las estrategias 1 a 28 son de 30 días (4 son 120 días, 10 son 300 días y 30 son 900 días); en las estrategias 29 a 36 son 6 ventanas de 35 días = 210 días (2026-02-03 a 2026-08-31) sobre LINKUSDT.
- **Neto** es el retorno neto de costos compuesto sobre todas las ventanas.
- **Rentabilidad anual** proyecta el neto a un año con `(1 + neto)^(365 / días de validación) - 1`, es decir, repitiendo el mismo ritmo de crecimiento compuesto. Con 4 ventanas (120 días) la proyección multiplica el ruido por más de tres; las de 30 ventanas son las más fiables; en las de 6 ventanas (210 días) la cifra anual también es una extrapolación ruidosa. Mantiene todos los supuestos de costos y simulación del Anexo A.
- **Break-even** es el costo máximo por lado, en bps, con el que el neto sigue siendo positivo.
- **Folds +** cuenta las ventanas de validación con retorno estrictamente positivo (las ventanas sin operaciones no cuentan; la 25 y la 27 tienen 2 cada una).
- **Aleatorio** es el percentil de la estrategia entre 200 sorteos de la misma señal con timing aleatorio.
- **DSR** es el Deflated Sharpe con los trials registrados en ese momento (en las estrategias 21 a 28 eran 21 a 28 los backtests registrados sobre BTCUSDT). En las estrategias 29 a 36 son 25 a 32 los backtests registrados sobre LINKUSDT (incluye los 24 backtests de las 16 estrategias previas de ese workspace).
- **IC (t)** es el IC de rangos del ridge de línea base (diagnóstico de señal con intervalo HAC). `n/d` indica que el valor no está recogido en este documento.
- Las estrategias 29 a 36 usan velas de 4h con una vista de 1d (cerrada o en formación según la regla) sobre LINKUSDT perpetuo; costos maker 2 / taker 5 bps más 1,0 bps de half spread estimado por fill, stop 2 ATR, objetivo 4 ATR y break-even a 2 ATR que cubre costos (perfil de riesgo del 2026-12-14); el funding no se modela y los resultados lo excluyen. El IC (t) de esas filas es el IC de rangos del ridge de línea base sobre `fwd_ret_24h` con período semanal (31 períodos), no el de una feature individual.
- Las 16 estrategias previas del workspace LINKUSDT (8 de 1h el 2026-12-13 y 8 de 4h el 2026-12-14) están documentadas en `DISCOVERY_RUN_2026-12-13.md` y `DISCOVERY_RUN_2026-12-14.md` de ese workspace y no se duplican en esta tabla.
- Las estrategias 37 a 44 son la ronda de oro XAUUSDc (OTC CFD, bróker Exness cuenta Cent; datos Dukascopy XAUUSD de 1 minuto en velas de 4h; la 38 en 1h; la 41 usa EURUSDc solo como contexto cross-asset). Tienen 30 ventanas de validación de 30 días = 900 días (2024-03-15 a 2026-08-31), datos desde 2022-09-01 y holdout [2026-09-01, 2026-12-15) sellado y nunca leído. Volumen: proxy de actividad/ticks (`volume_ticks`) autorizado por el usuario (el oro OTC no tiene volumen real gratuito); costos maker 0,5 / taker 0,5 bps más 0,5 bps de half spread estimado por fill, stop 2 ATR, objetivo 4 ATR, break-even a 2 ATR, cuenta 22.484,66 USC = 224,85 USD, contrato 1,0 oz/lote, lote mínimo 0,01; swaps no modelados y excluidos. El DSR de las filas 37 a 44 usa los trials registrados en ese momento (37: 1; 38: 2; 39: 3; 40: 4; 41: 5; 42: 6; 43: 7; 44: 8 backtests de oro). El IC (t) de esas filas es el del último run de ridge de línea base tras corregir `features.py` (se eliminó la columna de timestamp que se había colado como feature en los primeros runs de 37 a 40; los backtests no cambiaron). Estado: rechazada si el neto es negativo con >=100 trades; inconclusa si el neto es positivo pero falla algún criterio. Las estrategias 43 y 44 se preseleccionaron con simulaciones en el período pre-validación [2020-01-01, 2024-03-15) sin leer ventanas de validación; esa búsqueda extra se declara en su `research.md` y NO está contada en el DSR del motor, por lo que su DSR es optimista.

- En las estrategias 21 a 28 (ronda 4, estrategias nuevas sobre los 3 años completos) el neto de las primeras 20 ventanas y el de las últimas 10 son, respectivamente: 21, -1,17% y -3,57%; 22, +1,45% y +1,72%; 23, +7,78% y +2,00%; 24, +0,01% y -3,77%; 25, +3,79% y +2,81%; 26, -2,42% y -0,83%; 27, +6,19% y +0,28%; 28, +7,33% y -3,68%. Las 30 ventanas son las mismas que usaron las estrategias 17 a 20; las 10 últimas ya las habían visto las rondas 2 y 3.
- En las estrategias 17 a 20 (re-test de ~3 años con las reglas de 14, 16, 10 y 11) el neto de las primeras 20 ventanas, que ninguna estrategia del workspace había visto, y el de las últimas 10 son, respectivamente: 17, -1,20% y +1,29%; 18, -13,07% y +1,90%; 19, +8,41% y +1,06%; 20, +11,93% y -0,22%.

## 2. Detalle de las estrategias

Las estrategias 1 a 28 operan BTCUSDT perpetuo (Binance USD-M) y salen con stop de 2 ATR y objetivo de 3 ATR, más un tiempo máximo de permanencia propio de cada regla; las 29 a 36 operan LINKUSDT perpetuo (Binance USD-M) con stop de 2 ATR, objetivo de 4 ATR y break-even a 2 ATR que cubre costos; las 37 a 44 operan XAUUSDc OTC (Dukascopy 1m) con stop 2 ATR, objetivo 4 ATR, break-even 2 ATR, costos maker 0,5 / taker 0,5 bps + 0,5 bps half spread estimado y volumen proxy de ticks. El identificador `run` permite ubicar cada resultado en el registro del experimento.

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


### 29. `adx_daily_trend_continuation_4h`

- **Activo:** LINKUSDT perpetuo
- **Temporalidad:** 4h con vista diaria cerrada
- **Descripción:** ADX/DMI de Wilder: régimen diario con ADX >= 20 y +DI/-DI del mismo signo; en 4h el spread +DI/-DI en el mismo sentido y volumen de 3 barras >= 0,8 veces la media de 24; estado continuo largo/corto.
- **Run:** c314a5ad7420

### 30. `aroon_daily_trend_onset_4h`

- **Activo:** LINKUSDT perpetuo
- **Temporalidad:** 4h con vista diaria cerrada
- **Descripción:** Aroon(25) diario y de 4h: oscilador diario y de 4h del mismo signo (extremo reciente a favor) con volumen de 3 barras >= 0,8 veces la media de 24; continuación en estado.
- **Run:** 63d2d14708ee

### 31. `obv_range_accumulation_4h`

- **Activo:** LINKUSDT perpetuo
- **Temporalidad:** 4h con vista diaria cerrada y barra diaria en formación
- **Descripción:** OBV de 4h: pendiente de 12 barras en el sentido de la tendencia EMA-20 diaria cerrada, rango de 12 barras <= 4 ATR y ritmo de volumen del día en formación >= 0,7 del día anterior a la misma altura; acumulación dentro de rango.
- **Run:** 58cd80fd43c2

### 32. `stochastic_daily_momentum_sync_4h`

- **Activo:** LINKUSDT perpetuo
- **Temporalidad:** 4h con vista diaria cerrada
- **Descripción:** Stochastic lento 14,3/3 en diario cerrado y en 4h: %K > %D en ambos, %K de 4h > 50 y volumen de 3 barras >= 0,8 veces la media de 24; sincronía de impulso.
- **Run:** f9b8b5d073ca

### 33. `elder_force_index_trend_4h`

- **Activo:** LINKUSDT perpetuo
- **Temporalidad:** 4h con vista diaria cerrada
- **Descripción:** Elder Force Index normalizado (EMA-13 de la variación de cierre por volumen): tendencia EMA-20 diaria cerrada, fuerza normalizada > 0 y creciente en 3 barras y volumen de 3 barras >= 0,8 veces la media de 24.
- **Run:** 437d06cc0fed

### 34. `emv_trend_ease_4h`

- **Activo:** LINKUSDT perpetuo
- **Temporalidad:** 4h con vista diaria cerrada
- **Descripción:** Ease of Movement suavizado de 14 barras: tendencia EMA-20 diaria cerrada, EMV > 0 y creciente en 4 barras con volumen de 3 barras <= 1,5 veces la media de 24; movimiento fácil sin clímax.
- **Run:** da981ff57be1

### 35. `psar_daily_trend_volume_4h`

- **Activo:** LINKUSDT perpetuo
- **Temporalidad:** 4h con vista diaria cerrada
- **Descripción:** Parabolic SAR (paso 0,02, máximo 0,2) de 4h: dirección del SAR alineada con la tendencia EMA-20 diaria cerrada y volumen de 3 barras >= 0,8 veces la media de 24.
- **Run:** 836f9c41a817

### 36. `mfi_daily_flow_regime_4h`

- **Activo:** LINKUSDT perpetuo
- **Temporalidad:** 4h con vista diaria cerrada
- **Descripción:** Money Flow Index de 14 períodos en diario cerrado y en 4h: ambos del mismo lado de 50 y MFI de 4h por encima/debajo de su media de 24 barras; régimen de flujo ponderado por volumen.
- **Run:** 67b5f4bb22a7

### 37. `gold_regression_trend_volume_4h`

- **Activo:** XAUUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 4h
- **Descripción:** Tendencia con regresión lineal: pendiente OLS de 30 barras operadas de 4h y su cambio en 6 barras, R² >= 0,5, posición del cierre en el rango de 24 barras (>= 0,75 largo, <= 0,25 corto) y volumen de 3 barras >= 1,1 veces la media de 24; estado largo/corto, stop 2 ATR y objetivo 4 ATR.
- **Run:** `f1cd9235a37a`

### 38. `gold_rsi_pullback_uptrend_1h`

- **Activo:** XAUUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 1h (solo largo, sesión 07:00-17:00 UTC)
- **Descripción:** Retroceso RSI de Wilder(14) <= 50 con giro de 3 barras >= 0 y volumen ordenado (3/24 <= 1,0) dentro de tendencia alcista (cierre sobre EMA120 operada y pendiente de 24 barras > 0); estado largo hasta 12 barras operadas, salida forzada al cierre de sesión; stop 2 ATR y objetivo 4 ATR.
- **Run:** `481ae91e52b2`

### 39. `gold_keltner_breakout_trend_4h`

- **Activo:** XAUUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 4h (solo largo)
- **Descripción:** Ruptura del canal de Keltner (cierre sobre EMA10 + 1,2 ATR10) con volumen de 3 barras >= 1,0 veces la media de 24; estado largo enganchado hasta que el cierre cae bajo la EMA10; stop 2 ATR y objetivo 4 ATR.
- **Run:** `e2a014035389`

### 40. `gold_rolling_vwap_trend_4h`

- **Activo:** XAUUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 4h (solo largo)
- **Descripción:** Tendencia sobre VWAP móvil de 40 barras operadas con precio ponderado por volumen: cierre sobre el VWAP, pendiente de 6 barras > 0 y volumen 3/24 >= 1,0 enganchan el estado largo hasta cierre bajo el VWAP o pendiente <= 0; stop 2 ATR y objetivo 4 ATR.
- **Run:** `73a1dc5b22ca`

### 41. `gold_bollinger_dollar_driver_4h`

- **Activo:** XAUUSDc (OTC CFD, Dukascopy 1m) con EURUSDc como contexto cross-asset (no operado)
- **Temporalidad:** 4h (solo largo)
- **Descripción:** Estado largo con Bollinger %B(20, 2σ) > 0,7 y subida de 3 barras, volumen 3/24 >= 1,0, retorno de EURUSD de 6 barras > 0 (dólar debilitándose) y correlación móvil de 60 observaciones de retornos oro-EURUSD > 0,2; salida con %B < 0,5 o correlación < 0; stop 2 ATR y objetivo 4 ATR.
- **Run:** `2515e12264ec`

### 42. `gold_ichimoku_cloud_trend_4h`

- **Activo:** XAUUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 4h (solo largo)
- **Descripción:** Ichimoku 9/26/52: cierre sobre la nube Senkou causal (spans calculados 26 barras atrás), Tenkan-sen sobre Kijun-sen y volumen 3/24 >= 1,0 enganchan el estado largo hasta cierre bajo Kijun-sen; stop 2 ATR y objetivo 4 ATR.
- **Run:** `670f4aacdec9`

### 43. `gold_bollinger_rebound_reversion_4h`

- **Activo:** XAUUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 4h (solo largo, evento a 6 barras)
- **Descripción:** Rebote en la parte baja del canal de Bollinger: %B(20, 2σ) entre 0,1 y 0,35 con cambio de 1 barra > 0 y volumen 3/24 <= 1,2; evento largo fijo de 6 barras operadas no solapadas; stop 2 ATR y objetivo 4 ATR.
- **Run:** `29e649918f7d`

### 44. `gold_hma_trend_volume_4h`

- **Activo:** XAUUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 4h (solo largo)
- **Descripción:** Tendencia con Hull Moving Average de 24 barras operadas: cierre sobre la HMA, pendiente de 6 barras > 0 y volumen 3/24 >= 1,0 enganchan el estado largo hasta cierre bajo la HMA; stop 2 ATR y objetivo 4 ATR.
- **Run:** `113c1d411c19`

## 3. Conclusiones

### 3.1 Veredicto

Ninguna de las 28 estrategias cumple los siete criterios de rentabilidad. Tres quedaron **inconclusas** con neto positivo y 6 de 7 criterios (la 20, la 23 y la 25); las tres fallan solo el Deflated Sharpe. La 1 también figura como inconclusa, pero no generó trades suficientes para evaluarse. Las demás con neto positivo fueron rechazadas.

La ronda LINKUSDT 2026-12-15 (estrategias 29 a 36) tampoco añadió ninguna rentable: ninguna cumple los siete criterios. La 32 es la única con neto positivo (+2,03%) y queda **inconclusa**, con 4 de 7 criterios; la 29 y la 31 son inconclusas por muestra (<100 trades) pese a neto negativo; las demás fueron rechazadas.

La ronda de oro XAUUSDc 2026-12-15/16 (estrategias 37 a 44, 8 estrategias, 900 días de validación) tampoco añadió ninguna rentable: las 37 y 38 perdieron antes de costos y quedan **rechazadas**; las 39 a 44 tienen neto positivo pero quedan **inconclusas** porque ninguna cumple los siete criterios. La 44 (`gold_hma_trend_volume_4h`) pasa 6 de 7 y falla solo el Deflated Sharpe (0,940 con 8 trials frente a 0,95); la 40 (`gold_rolling_vwap_trend_4h`) pasa 5 de 7 y falla DSR (0,881) y el control aleatorio (88%); la 43 (`gold_bollinger_rebound_reversion_4h`) pasa 5 de 7 y falla DSR (0,085) y aleatorio (84%); las 39, 41 y 42 pasan 4 de 7.

### 3.2 Mejores estrategias encontradas

| # | Estrategia | TF | Neto | Rentabilidad anual | Estado | Qué dicen las pruebas |
|---|---|---|---|---|---|---|
| 25 | `garch_calm_shock_continuation_1h` | 1h | +6,70% | +2,66% | **inconclusa** | Pasa 6 de 7; solo falla el Deflated Sharpe. 162 trades, 18/30 ventanas positivas (el mínimo), break-even de 8,91 bps (el segundo mayor del workspace), supera al 96% de los sorteos, Sharpe de 0,89 y IC del ridge significativo (+0,051, t 3,25). Ambas mitades de la muestra son positivas (+3,79% y +2,81%). |
| 23 | `failed_breakout_spring_upthrust_1h` | 1h | +9,94% | +3,92% | **inconclusa** | Pasa 6 de 7; solo falla el Deflated Sharpe. 432 trades, 18/30 ventanas positivas (el mínimo), break-even de 5,46 bps, supera al 98% de los sorteos, Sharpe de 0,88. IC del ridge nulo (+0,009, t 0,46). Ambas mitades positivas (+7,78% y +2,00%), con la ganancia concentrada en las primeras 20 ventanas. |
| 20 | `marubozu_volume_continuation_1h_3y` | 1h | +11,67% | +4,58% | **inconclusa** | Pasa 6 de 7; solo falla el Deflated Sharpe. 602 trades, 18/30 ventanas positivas, supera al 99% de los sorteos, Sharpe de 0,88. Toda la ganancia viene de las primeras 20 ventanas (+11,93%); las últimas 10 quedan planas (-0,22%). |
| 32 | `stochastic_daily_momentum_sync_4h` | 4h | +2,03% | +3,55% | **inconclusa** | Pasa 4 de 7: neto positivo, 110 trades (>=100), 4/6 ventanas positivas y drawdown 2,12% (<15%). Falla el múltiplo de costo (break-even 10,13 bps = 1,7x, se exige 2x), el Deflated Sharpe (0,026 con 28 trials) y el control aleatorio (85%, se exige 95%). IC del ridge +0,142 (t 2,94). |
| 44 | `gold_hma_trend_volume_4h` | 4h | +8,06% | +3,19% | **inconclusa** | Pasa 6 de 7; solo falla el Deflated Sharpe (0,940 con 8 trials, umbral 0,95). 214 trades, 22/30 ventanas positivas (73%), break-even de 10,41 bps (10,4x), percentil aleatorio 98%, drawdown 0,85%, Sharpe 1,53 y el mejor IC del run (+0,074, t 2,30, p 0,023). La longitud HMA24 se seleccionó en entrenamiento (no contada en el DSR: 0,940 es optimista). Candidata fuerte, no rentable. |
| 40 | `gold_rolling_vwap_trend_4h` | 4h | +10,86% | +4,27% | **inconclusa** | Pasa 5 de 7: neto, 246 trades, 19/30 ventanas (63%), break-even 12,30 bps (12,3x), drawdown 1,10%. Falla DSR (0,881 con 4 trials) y aleatorio (88% vs 95%). Sharpe 1,38, payoff 1,84, IC +0,038 (t 0,93). |
| 43 | `gold_bollinger_rebound_reversion_4h` | 4h | +2,37% | +0,96% | **inconclusa** | Pasa 5 de 7: neto, 166 trades, 18/30 ventanas (60%, el mínimo), break-even 4,49 bps (4,5x), drawdown 1,95%. Falla DSR (0,085 con 7 trials) y aleatorio (84%). IC nulo (+0,000, t 0,01); screening de entrenamiento divulgado y no contado en el DSR. |
| 39 | `gold_keltner_breakout_trend_4h` | 4h | +5,99% | +2,39% | **inconclusa** | Pasa 4 de 7: neto, 163 trades, break-even 10,31 bps (10,3x), drawdown 0,88%. Falla ventanas positivas (17/30, 57%), DSR (0,862 con 3 trials) y aleatorio (74%). Sharpe 1,12, IC +0,022 (t 0,72). |
| 41 | `gold_bollinger_dollar_driver_4h` | 4h | +4,07% | +1,63% | **inconclusa** | Pasa 4 de 7: neto, 157 trades, break-even 8,45 bps (8,5x), drawdown 0,99%. Falla ventanas positivas (15/30), DSR (0,310 con 5 trials) y aleatorio (55%). Con EURUSDc de contexto; Sharpe 0,75, IC +0,024 (t 0,65). |
| 42 | `gold_ichimoku_cloud_trend_4h` | 4h | +7,64% | +3,03% | **inconclusa** | Pasa 4 de 7: neto, 237 trades, break-even 10,10 bps (10,1x), drawdown 1,22%. Falla ventanas positivas (16/30), DSR (0,659 con 6 trials) y aleatorio (52%). Sharpe 1,09, IC +0,069 (t 1,93, p 0,055). |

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

**Candidata 32 (LINKUSDT, ronda 29 a 36).** Es la única de las ocho con neto positivo: +2,03% en 210 días (+3,55% anualizado), 110 trades, 4/6 ventanas positivas, payoff 1,88 y drawdown máximo 2,12%. Supera al 85% de los sorteos aleatorios con las mismas salidas y tiene IC del ridge +0,142 (t 2,94), pero no es rentable: su break-even es 10,13 bps (1,7x el costo asumido de 6 bps, por debajo del 2x exigido), el Deflated Sharpe es 0,026 con 28 trials y el percentil aleatorio no llega al 95%. Además su ganancia está concentrada en la primera ventana (+2,07% de los +2,03% totales; las otras cinco suman ≈0,00%), con una expectativa de +0,018% del capital por trade; a 2x el costo asumido el neto sería de unos -0,9%. Ver [Anexo B3](#anexo-b3-revisión-independiente-de-la-candidata-32).

**Ronda de oro XAUUSDc (estrategias 37 a 44, 900 días).** Ninguna de las seis inconclusas de oro demuestra aún un edge operable; la 44 es la candidata más fuerte del run completo y la 40 la segunda:

- **La 44 (HMA24)** gana +8,06% neto (+3,19% anualizado) con 214 trades, 22/30 ventanas positivas (73%), payoff 1,83, Sharpe 1,53, drawdown 0,85%, break-even 10,41 bps (10,4x), percentil aleatorio 98% e IC del ridge +0,074 (t 2,30, p 0,023). Falla solo el Deflated Sharpe: 0,940 con 8 trials, a 0,010 del umbral. Además la longitud HMA24 se eligió mirando dos tramos de entrenamiento (2020-01 a 2024-03), búsqueda que el motor no cuenta en el DSR; el 0,940 ya es optimista y no autoriza a llamarla rentable.
- **La 40 (VWAP móvil 40)** gana +10,86% neto (+4,27% anualizado), 246 trades, 19/30 ventanas positivas, payoff 1,84, Sharpe 1,38, drawdown 1,10%, break-even 12,30 bps (12,3x) e IC +0,038 (t 0,93); falla DSR (0,881 con 4 trials) y control aleatorio (88%).
- **Costos y muestra:** en oro el costo asumido (1 bps por lado, medio spread estimado) es diminuto frente al bruto: las seis positivas sobreviven entre 4,5x y 12,3x el costo. El límite no es el spread sino el Deflated Sharpe a 8 trials y, en varias, el control aleatorio y las ventanas positivas. Con Sharpe ~1,5 en 2,5 años, el error estándar ronda 0,6; el holdout sellado [2026-09-01, 2026-12-15) no se leyó.
- **Volumen y datos:** todo el run de oro usa el proxy `volume_ticks` de Dukascopy (actividad del feed OTC, no volumen real negociado), autorizado por el usuario; los resultados pueden estar distorsionados por ese proxy. Los swaps diarios no se modelan y quedan excluidos; la 41 usó EURUSDc solo como contexto (no operado ni simulado).

### 3.4 Hallazgos transversales

1. **Los casi aciertos con poca historia eran suerte.** `kalman_trend_initiation_volume_1h` y `tsmom_volume_confirmed_4h` parecían prometedores con 10 ventanas y se desvanecieron al probar ~3 años.
2. **La mayoría de las reglas contratendencia no tuvo ventaja bruta** (`liquidation_flush_absorption_15m`, `price_flow_divergence_extreme_15m`, `vwap_stretch_deceleration_15m`, `funding_window_crowding_fade_15m`, `climax_reversal_1h`, `thin_volume_move_fade_1h`). La que sí tuvo bruto positivo es `failed_breakout_spring_upthrust_1h`, que no se apoya en un movimiento estirado sino en un nivel rechazado dentro de la misma barra; y `kalman_gap_calm_reversion_1h`, que solo opera en régimen calmo.
3. **Los costos pesan más cuanto más corto es el cadence.** Pasar la misma regla de flujo de 1h a 4h convirtió un resultado de -1,83% en +1,06%.
4. **Un IC significativo no garantiza una estrategia, y uno nulo no la descarta.** `round_number_fresh_break_1h` tuvo el IC más alto de la ronda 4 (+0,087, t 4,38, inflado por features en dólares no estacionarias) y un bruto negativo; `failed_breakout_spring_upthrust_1h` tuvo un IC nulo y +9,94%. El IC se mide en todas las horas; las reglas operan un 1 a 3% de ellas con salidas fijas.
5. **Lo que dio neto positivo en la ronda 4 son eventos extremos con volumen y régimen.** Las reglas con neto positivo y bruto sólido (23, 25 y 27, más la 28 con menor margen) operan barras extremas con volumen alto. Junto con la 20 (marubozu), reglas con mecanismos distintos dan resultados parecidos sobre las mismas 900 días, lo que sugiere que el factor común (el evento de volumen y la mecánica de las barreras) hace el trabajo y la dirección poco. Un control con la dirección invertida sobre los mismos disparos lo decidiría y no se ha hecho.
6. **Estandarizar por un modelo de volatilidad mejoró el margen de costos, no la significación.** La 25 (GARCH) y la 27 (Kalman más GARCH) tienen los mayores break-even del workspace (8,91 y 10,86 bps), pero también las muestras más pequeñas (162 y 128 trades) y operaciones agrupadas. El HMM (28) no mejoró a la regla de GARCH.
7. **El Deflated Sharpe de 0,95 es muy exigente para estas muestras.** Ninguna estrategia estuvo cerca; con un Sharpe de ~0,9 en 2,5 años no se alcanza con ningún número de trials. Bajar el umbral a 0,80 o 0,90 no cambiaría ningún veredicto.
8. **La ronda LINKUSDT 29 a 36 confirmó que el IC del modelo no certifica la estrategia.** El MFI (36) tuvo uno de los IC más altos de la ronda (+0,119, t 3,31) y perdió 7,89% bruto con 24,1% de acierto; Aroon (30) tuvo +0,159 (t 2,82) y perdió 1,23% bruto. En cambio la única con neto positivo (32, stochastic) tuvo IC +0,142 y un payoff de 1,88 que sobrevivió el costo en parte, aunque no el 2x.
9. **Seis de las ocho reglas de 4h con vista diaria perdieron antes de costos** (29, 30, 33, 35, 36 y marginalmente 34 con +0,55% bruto); las dos con bruto positivo (31 OBV +1,11%, 34 EMV +0,55%) se quedaron sin margen de costos. La única con neto positivo (32) tenía el segundo mayor bruto de la ronda (+5,03%) y un payoff 1,88, pero su break-even de 10,13 bps no alcanza 2x.
10. **La muestra dejó de ser el límite principal en esta ronda:** seis de ocho superaron 100 trades (98 en 31 y 68 en 29 son la excepción), así que el veredicto fue por costos, DSR y control aleatorio, no por falta de trades. Solo la 32 supera el percentil 50 del control aleatorio; las otras siete quedan entre el percentil 2 y el 39.


11. **En oro 2024-2026 dominaron las tendencias largas y el sesgo largo:** las reglas long-only con estado enganchado (VWAP 40, HMA24, Keltner, Ichimoku) dieron netos +6% a +10,9% y Sharpe 1,1 a 1,5; las dos únicas con neto negativo (37 y 38) fueron la regresión con aceleración y el retroceso RSI 1h.
12. **El costo no fue la restricción en oro:** el break-even de las seis positivas fue 4,5x a 12,3x el costo asumido (1 bps por lado); el cuello fue el Deflated Sharpe, el control aleatorio y en varias las ventanas positivas.
13. **El control aleatorio castiga estados persistentes de alta exposición:** Keltner, Ichimoku y Bollinger-EURUSD quedaron en percentiles 52-74%; estados con timing más selectivo (HMA 98%, VWAP 88%, rebote Bollinger 84%) lo superaron. En un mercado alcista, rotar la misma señal conserva la exposición larga y captura gran parte de la deriva.
14. **El único experimento cross-asset (41, EURUSDc conductor + correlación) rindió menos que las variantes solo-oro** (41 +4,07% vs 40 +10,86%): el filtro de dólar redujo exposición y no añadió edge en esta muestra. El activo de referencia se validó como contexto, no se operó ni se simuló.
15. **El IC del modelo no certificó la estrategia:** la 38 tuvo IC muy negativo y significativo (-0,123, t -5,64) y perdió; la 44 tuvo el mejor IC (+0,074, t 2,30) y el mejor neto; la 41 y la 42 con IC moderado quedaron lejos del aleatorio; la 43 con IC nulo (+0,000) logró 84% aleatorio y 5/7.
16. **Deflated Sharpe a 8 trials sobre 900 días es el límite:** la 44 se quedó a 0,010 del umbral (0,940). El DSR del motor usa los Sharpe nativos por barra registrados en el workspace y mezcla cadencias (la 38 en 1h se penaliza frente a las de 4h); es una limitación del motor, no cambia el veredicto (la 38 perdió antes de costos).
17. **La búsqueda real superó la registrada:** 8 backtests de oro registrados, más los runs de ridge (no cuentan para el DSR) y la selección pre-validación en entrenamiento de las estrategias 43 y 44 (no contada); el DSR de esas dos es optimista y ningún veredicto cambia a rentable.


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
| Ronda 5 (8 estrategias nuevas, 4h + vista 1d, LINKUSDT) | 6 ventanas de 35 días (210 días, 2026-02-03 a 2026-08-31), datos desde 2025-10-01; 1d cerrado con `mtf.on_closed` (y 1d en formación solo en la 31); costos maker 2 / taker 5 bps + 1,0 bps half spread estimado; perfil con stop 2 ATR, objetivo 4 ATR y break-even a 2 ATR; holdout [2026-09-01, 2026-12-13) sellado y nunca leído |
| Ronda 6 (8 estrategias nuevas, oro XAUUSDc) | 4h (7 reglas) y 1h (38) sobre XAUUSDc OTC CFD (Dukascopy XAUUSD 1m, proxy de volumen `volume_ticks` autorizado); 30 ventanas de 30D = 900 días (2024-03-15 a 2026-08-31), datos desde 2022-09-01, holdout [2026-09-01, 2026-12-15) sellado y nunca leído; cuenta 22.484,66 USC = 224,85 USD, contrato 1,0 oz/lote, lote mínimo 0,01; costos maker 0,5 / taker 0,5 bps + 0,5 bps half spread estimado por fill; stop 2 ATR, objetivo 4 ATR, break-even 2 ATR; swaps no modelados y excluidos; EURUSDc (1461 días validados, 2022-09-01 a 2026-08-31) solo como contexto en la 41; 43 y 44 preseleccionadas en entrenamiento [2020-01-01, 2024-03-15) sin leer validación (búsqueda extra no contada en el DSR) |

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

## Anexo B3. Revisión independiente de la candidata 32

Estado: **inconclusa**. La revisó un agente de sesgos y otro de interpretación de resultados, sin acceso al holdout.

- **Lectura de resultados.** +2,03% neto sobre 210 días (+3,55% anualizado, extrapolación ruidosa), 110 trades, 4/6 ventanas positivas, payoff 1,88, drawdown 2,12% y Sharpe anualizado +0,56. Pasa neto positivo, mínimo de trades, ventanas positivas y drawdown; falla el múltiplo de costo (break-even 10,13 bps = 1,7x, frente a 12 bps para 2x), el Deflated Sharpe (0,026 con 28 trials acumulados) y el percentil aleatorio (85% frente a 95%).
- **Costos: el punto decisivo.** El bruto es +5,03%; comisiones 2,48% más slippage 0,49% consumen el 59% del bruto. A 2x el costo asumido el neto sería de unos -0,9%; el margen que falta es de 1,9 bps (18%). Los objetivos se llenan al tocarse sin cola, el spread real no está medido y el funding no está modelado.
- **Concentración y muestra.** La ventana 1 aporta +2,07% de los +2,03% totales; las otras cinco suman ≈0,00% (+0,08, -1,69, -0,49, +1,14, +0,96). La expectativa es +0,018% del capital por trade (~0,018R al 1% de riesgo); uno o dos trades pueden borrarla. El error estándar del Sharpe anualizado en 0,575 años es ~1,3, así que +0,56 está a ~0,4 errores estándar de cero incluso antes de deflactar. 110 trades apenas superan el piso de 100.
- **Búsqueda.** El motor cuenta 28 trials sobre LINKUSDT (24 previos + 8 nuevos); no cuenta los 8 configs ridge (1 por experimento), ni las tres calibraciones de frecuencia pre-validación (Aroon de 70/30 a oscilador por cero, OBV de rango 3 a 4 ATR, EMV de techo de volumen 1,2 a 1,5), ni la búsqueda efectiva heredada de O(10²). Todo eso solo baja el DSR; ningún veredicto cambia.
- **Auditoría de sesgos.** Sin look-ahead ni fuga en `features.py`/`strategy.py` ni en `mtf.on_closed` (solo ventanas móviles causales y la última barra diaria cerrada; el estocástico diario no usa la barra en formación); timing de ejecución, costos y perfil de riesgo coinciden con el motor; holdout [2026-09-01, 2026-12-13) sellado y sin ningún archivo posterior a 2026-08-31. El DSR de 0,026 cuenta 28 de los 32 backtests finales (24 previos + 8 nuevos), no cuenta los 8 configs ridge ni las tres calibraciones de frecuencia pre-validación; corregir el conteo solo lo baja. Veredicto de la revisión: "no profitable strategy was found; the candidate is inconclusive only" está respaldado.
- **Holdout.** [2026-09-01, 2026-12-13) nunca evaluado; las conclusiones valen solo para las 6 ventanas de validación. La candidata es una candidata, no una conclusión.

## Anexo B4. Revisión de las candidatas de oro 44 y 40

Estado: **inconclusas**. Revisión de consistencia de este documento (look-ahead, datos, costos, muestra, DSR, control aleatorio y holdout); ninguna es rentable según los siete criterios.

- **Lectura de la 44 (`gold_hma_trend_volume_4h`):** +8,06% neto (+3,19% anualizado) en 900 días, 214 trades, 22/30 ventanas positivas, payoff 1,83, Sharpe 1,53, drawdown máximo 0,85%, break-even 10,41 bps (10,4x el costo asumido), percentil aleatorio 98% e IC del ridge +0,074 (t 2,30, p 0,023). Pasa 6 de 7 criterios y falla solo el Deflated Sharpe (0,940 con 8 trials frente a 0,95). La 40 (`gold_rolling_vwap_trend_4h`) suma +10,86% neto (+4,27% anualizado), 246 trades, 19/30 ventanas, Sharpe 1,38, drawdown 1,10%, break-even 12,30 bps (12,3x) e IC +0,038 (t 0,93); pasa 5 de 7 y falla DSR (0,881) y aleatorio (88%).
- **Sin look-ahead ni fuga:** la HMA y el VWAP móvil se calculan solo sobre barras operadas con ventanas causales; el estado enganchado es una recursión hacia adelante sobre cierres pasados; la máscara de sesión usa el timestamp de cierre (tiempo de ejecución de la apertura siguiente) y es causal; los tests de truncamiento de `features.py`/`strategy.py` pasan y el holdout [2026-09-01, 2026-12-15) nunca se cargó (los archivos crudos y validados terminan el 2026-08-31).
- **Dirty data y volumen:** los datos son velas Dukascopy XAUUSDc de 1 minuto agregadas a 4h; las barras planas de sesión cerrada tienen volumen cero y no entran en los indicadores; el volumen es el proxy de actividad/ticks `volume_ticks` autorizado por el usuario (no volumen real negociado) y puede distorsionar las features de volumen y el VWAP ponderado.
- **Costos, ejecución y riesgo:** costos maker 0,5 / taker 0,5 bps más 0,5 bps de half spread estimado por fill (1,0 bps por lado en órdenes de mercado), stop 2 ATR, objetivo 4 ATR, break-even a 2 ATR que cubre costos, riesgo 1% y tope de concentración 25% sobre 22.484,66 USC; el lote mínimo de 0,01 oz y el tope del 25% dominan el tamaño y hacen que el riesgo efectivo sea menor que el 1% nominal (4 y 2 señales omitidas por lote mínimo en 44 y 40). Los swaps no se modelan y quedan excluidos; los objetivos se llenan al tocarse sin cola, lo que favorece el resultado.
- **Muestra, búsqueda y DSR:** 8 backtests de oro registrados sobre las mismas 900 días; el DSR de la 44 (0,940) ya está por debajo de 0,95 y es optimista porque la longitud HMA24 se eligió en dos tramos de entrenamiento [2020-01-01, 2024-03-15) (y la 43 también tuvo screening de entrenamiento), búsqueda que el motor no cuenta. El DSR del motor además mezcla Sharpe nativos por barra de cadencias distintas (la 38 en 1h frente a las de 4h). Con Sharpe ~1,5 en 2,5 años, el error estándar es ~0,6.
- **Control aleatorio y régimen:** la 44 supera al 97,5% de 200 rotaciones aleatorias de su misma señal (mediana +2,89%, 5-95% -0,94%..+7,35%) y la 40 al 88,5% (mediana +7,43%, 5-95% +2,47%..+11,97%); el período de validación 2024-2026 es un régimen alcista fuerte del oro y las reglas son long-only, por lo que la persistencia fuera de ese régimen no está probada.
- **Veredicto de revisión:** ninguna estrategia de oro cumple los siete criterios; la 44 es una candidata fuerte (6/7, falla DSR por 0,010) y la 40 una candidata secundaria (5/7). El holdout sigue sellado y solo se evaluaría una vez, con el pipeline congelado, si el usuario lo pide. La siguiente evidencia útil es la regla congelada en meses nuevos o datos con volumen real y spread medido, no ajustar umbrales sobre estas ventanas.

## Anexo C. Limitaciones

- Un solo activo y unos 3 años de historia, con un régimen concreto. Las 28 estrategias comparten las mismas ventanas de validación.
- Los parámetros congelados del GARCH y del HMM se ajustaron con datos de 2023-10 a 2024-05 y se aplican durante 2,5 años: pueden estar desactualizados. Los priores del filtro de Kalman se declaran, no se estiman.
- Costos: comisión cero y half spread de 1 bps son supuestos; el spread real del instrumento no está medido. No se modela funding ni swaps.
- Los objetivos se llenan al tocarse sin costo ni cola, lo que favorece los resultados.
- Los retornos por ventana se componen desde un capital reiniciado (10.000 USD); no son una única curva de capital continua, y el drawdown reportado es el peor dentro de una ventana. La rentabilidad anual de la sección 1 extrapola ese retorno compuesto y no es una rentabilidad observada de 12 meses.
- El tope de concentración del 25% limita el tamaño real: el riesgo efectivo por operación es bastante menor que el 1% nominal.
- Las ventanas del re-test de 3 años se solapan en un tercio con las de la ronda 2, y las 20 ventanas inéditas lo son solo para cada estrategia concreta que se re-testeó.
- Los parámetros de algunas reglas (ventanas y umbrales) se eligieron mirando solo cuántas entradas producían, sin retornos, para alcanzar el mínimo de 100 trades; está declarado en cada `strategy.md`.
- La ronda LINKUSDT 29 a 36 usa un solo activo (LINKUSDT), 210 días de validación (6 ventanas de 35 días) y una vista diaria derivada de las mismas velas de 4h; el IC y el holdout tienen menos observaciones que en BTCUSDT. Los resultados excluyen funding y usan un half spread estimado de 1,0 bps; el apalancamiento quedó sin fijar en el perfil.

- La ronda de oro 37 a 44 usa un solo activo (XAUUSDc OTC CFD), un solo período de validación de 900 días (2024-03-15 a 2026-08-31) dominado por una tendencia alcista fuerte, y datos de un solo proveedor (Dukascopy XAUUSD 1m) en velas de 4h (la 38 en 1h).
- El volumen de oro es un proxy de actividad/ticks del feed OTC (`volume_ticks`), no volumen real negociado; las features de volumen y el VWAP ponderado pueden estar distorsionados. Los swaps diarios no se modelan; el spread es un half spread estimado de 0,5 bps + 0,5 bps de comisiones (1,0 bps por lado en órdenes de mercado).
- La cuenta simulada (22.484,66 USC = 224,85 USD) con contrato de 1,0 oz y lote mínimo 0,01 hace que el tope de concentración del 25% y el redondeo por lote dominen el tamaño: varias estrategias omitieron señales por lote mínimo (17 en la 43) y el riesgo efectivo por operación es menor que el 1% nominal.
- La selección de las estrategias 43 y 44 se hizo con simulaciones en el período pre-validación [2020-01-01, 2024-03-15) (dos tramos) antes de correr la validación; esa búsqueda no está contada en el DSR del motor y hace que sus DSR sean optimistas. El DSR del motor mezcla Sharpe nativos por barra de cadencias distintas (1h en la 38 y 4h en el resto).


## Anexo D. Pendientes

- Medir el spread real del instrumento en el broker y repetir el barrido de costos; incluir funding o swaps.
- Dividir el PnL entre largos y cortos y hacer un control con la dirección invertida sobre los mismos disparos.
- Para las candidatas 20, 23 y 25: reparto largos/cortos, control con la dirección invertida y la regla congelada en datos nuevos con el número de trials declarado antes (ver Anexo B2).
- Probar la regla congelada en otro activo líquido (por ejemplo ETHUSDT, ya viable con velas de 1 minuto) o en meses nuevos, con el número de trials declarado de antemano.
- El holdout (46 días, unos 30 trades) solo se ofrecería con el pipeline congelado y si se pide; tiene muy poco poder estadístico.
- Para la ronda LINKUSDT 29 a 36: medir el spread real, modelar funding y revisar si la candidata 32 conserva su margen al 2x con costos medidos; sus features 4h+1d podrían probarse como label de barreras en una nueva versión pre-registrada.

- Para la ronda de oro: medir el spread real de XAUUSDc en MT5/Exness y repetir el barrido de costos; modelar swaps; repetir con volumen real (futuros COMEX u otro proveedor) si el usuario lo consigue; probar la 44 y la 40 congeladas en meses nuevos o en el holdout [2026-09-01, 2026-12-15) solo si el usuario lo pide con el pipeline congelado; revisar si el DSR del motor debe estandarizar los Sharpe nativos por cadencia; documentar y contar en un registro las búsquedas de entrenamiento.
