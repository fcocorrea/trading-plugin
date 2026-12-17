# Resultados del descubrimiento de estrategias

Resumen de las 75 estrategias evaluadas hasta el 2026-12-17 con el flujo `/trading:discover` del plugin sobre BTCUSDT, LINKUSDT y ETHUSDT perpetuos (Binance USD-M), oro XAUUSDc y EURUSDc OTC (Dukascopy 1m) y el Nasdaq 100 CFD USTECc (MT5 1m). Es investigación y simulación, no una recomendación de inversión. **Ninguna estrategia cumplió los siete criterios de rentabilidad**; las que quedaron inconclusas se indican en la tabla.

Los experimentos completos (reglas, features, tests, conclusiones y registro de ejecuciones) viven en los workspaces locales `C:\trading-lab\experiments\<nombre>` (estrategias 1 a 28, 45 a 50 y 59 a 75) y `C:\Users\franc\OneDrive\Escritorio\Proyectos\Trading\trading-lab\experiments\<nombre>` (estrategias 29 a 44 y 51 a 58). No están en este repositorio; este documento recoge sus cifras y conclusiones.

## 1. Resultados de las 75 estrategias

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
| 45 | `btc_led_eth_residual_catchup_1h` | 1h | 30 | 367 | +4,20% | +1,68% | 2,75 bps | 17/30 | 64% | 0,692 | -0,027 (-1,63) | rechazada |
| 46 | `eth_idiosyncratic_flow_continuation_1h` | 1h | 30 | 470 | -8,96% | -3,74% | 0 bps | 13/30 | 20% | 0,044 | -0,006 (-0,28) | rechazada |
| 47 | `intraday_momentum_us_session_1h` | 1h | 30 | 111 | +10,22% | +4,03% | 18,95 bps | 18/30 | 99% | 0,797 | -0,021 (-0,78) | inconclusa |
| 48 | `flow_absorption_daily_trend_1h` | 1h | 30 | 120 | -7,69% | -3,19% | 0 bps | 5/30 | 0% | 0,000 | -0,081 (-3,39) | rechazada |
| 49 | `engulfing_volume_candle_exits_btc` | 5m / 15m / 1h | 30 | 13.815 / 4.209 / 1.116 | -40,20% / -5,44% / -15,41% | -18,82% / -2,24% / -6,56% | <1 / ~0,7 / 0 bps | 3/30 / 14/30 / 9/30 | 0% / 92% / 1% | 0,000 | n/d | rechazada |
| 50 | `volume_divergence_small_candle_btc` | 5m / 15m / 1h | 30 | 2.718 / 893 / 275 | +2,46% / -7,20% / -6,84% | +0,99% / -2,98% / -2,83% | ~1,2 / 0 / 0 bps | 16/30 / 7/30 / 9/30 | 98% / 13% / 13% | 0,000 | n/d | rechazada |
| 51 | `eurusd_pivot_rejection_1h` | 1h | 30 | 188 | -0,59% | -0,24% | 0 bps | 11/30 | 31% | 0,122 | +0,039 (2,34) | rechazada |
| 52 | `eurusd_london_fix_reversal_1h` | 1h | 30 | 222 | -1,34% | -0,55% | 0 bps | 8/30 | 2% | 0,000 | -0,000 (-0,02) | rechazada |
| 53 | `eurusd_asia_williams_reversion_1h` | 1h | 30 | 136 | -0,16% | -0,06% | 0,24 bps (0,5x) | 13/30 | 67% | 0,016 | +0,037 (2,00) | rechazada |
| 54 | `eurusd_kama_efficiency_trend_1h` | 1h | 30 | 621 | -1,24% | -0,50% | 0,03 bps (0,1x) | 10/30 | 35% | 0,001 | +0,020 (1,23) | rechazada |
| 55 | `eurusd_vortex_trend_1h` | 1h | 30 | 210 | -0,42% | -0,17% | 0 bps | 10/30 | 38% | 0,004 | +0,051 (3,28) | rechazada |
| 56 | `eurusd_ultimate_oscillator_reversal_1h` | 1h | 30 | 232 | -1,88% | -0,77% | 0 bps | 9/30 | 0% | 0,000 | -0,013 (-0,82) | rechazada |
| 57 | `eurusd_gold_dollar_driver_1h` | 1h | 30 | 328 | -1,50% | -0,61% | 0 bps | 11/30 | 5% | 0,000 | +0,010 (0,67) | rechazada |
| 58 | `eurusd_trix_momentum_1h` | 1h | 30 | 180 | -0,29% | -0,12% | 0,15 bps (0,3x) | 13/30 | 42% | 0,000 | +0,010 (0,63) | rechazada |
| 59 | `orb_nasdaq_us_open_15m` | 15m | 60 | 554 | +1,80% | +0,36% | 1,04 bps (2,1x) | 32/60 | 83% | 0,647 | -0,040 (-1,71) | rechazada |
| 60 | `gap_fade_thin_open_volume_15m` | 15m | 60 | 169 | -1,42% | -0,29% | 0 bps | 18/60 | 12% | 0,042 | n/d (falló) | rechazada |
| 61 | `double_bottom_top_volume_neckline_5m` | 5m | 60 | 220 | -2,03% | -0,42% | 0 bps | 24/60 | 6% | 0,002 | -0,006 (-0,30) | rechazada |
| 62 | `rsi_divergence_swing_volume_5m` | 5m | 60 | 200 | -0,58% | -0,12% | 0 bps | 23/60 | 49% | 0,017 | n/d (falló) | rechazada |
| 63 | `gap_and_go_open_volume_confirmation_15m` | 15m | 60 | 177 | +1,02% | +0,21% | 1,83 bps (3,7x) | 28/60 | 87% | 0,353 | n/d | rechazada |
| 64 | `session_vwap_trend_pullback_15m` | 15m | 60 | 123 | -2,01% | -0,41% | 0 bps | 21/60 | 6% | 0,001 | +0,022 (1,15) | rechazada |
| 65 | `ema_cross_trend_volume_15m` | 15m | 60 | 175 | +2,91% | +0,58% | 3,66 bps (7,3x) | 26/60 | 99% | 0,510 | -0,001 (-0,06) | inconclusa |
| 66 | `prior_close_strength_continuation_15m` | 15m | 60 | 128 | -2,10% | -0,43% | 0 bps | 22/60 | 1% | 0,000 | n/d | rechazada |
| 67 | `prior_day_sweep_choch_5m` | 5m | 60 | 140 | -2,00% | -0,41% | 0 bps | 22/60 | 4% | 0,000 | +0,004 (0,23) | rechazada |
| 68 | `bos_fvg_retrace_15m` | 15m | 60 | 284 | +3,36% | +0,67% | 2,78 bps (5,6x) | 32/60 | 99% | 0,431 | n/d (falló) | inconclusa |
| 69 | `bos_order_block_retest_15m` | 15m | 60 | 278 | +0,95% | +0,19% | 1,16 bps (2,3x) | 27/60 | 88% | 0,047 | -0,012 (-0,36) | rechazada |
| 70 | `equal_lows_highs_sweep_reversal_5m` | 5m | 60 | 132 | -1,06% | -0,22% | 0 bps | 14/60 | 4% | 0,000 | n/d (falló) | rechazada |
| 71 | `htf_bias_discount_choch_5m` | 5m | 60 | 126 | +0,27% | +0,05% | 0,89 bps (1,8x) | 22/60 | 80% | 0,000 | -0,004 (-0,33) | rechazada |
| 72 | `inverse_fvg_reclaim_15m` | 15m | 60 | 290 | -3,37% | -0,69% | 0 bps | 20/60 | 4% | 0,000 | +0,010 (0,49) | rechazada |
| 73 | `judas_swing_midnight_open_5m` | 5m | 60 | 298 | +1,23% | +0,25% | 1,25 bps (2,5x) | 29/60 | 91% | 0,000 | -0,055 (-3,38) | rechazada |
| 74 | `silver_bullet_fvg_5m` | 5m | 60 | 436 | +1,05% | +0,21% | 0,92 bps (1,8x) | 26/60 | 93% | 0,000 | -0,052 (-1,25) | rechazada |
| 75 | `smt_divergence_sweep_reclaim_5m` | 5m | 60 | 513 | -1,89% | -0,39% | 0 bps | 22/60 | 16% | 0,000 | -0,014 (-1,12) | rechazada |

### Cómo leer la tabla

- **TF** es la temporalidad de las barras. **Ventanas** son las ventanas de validación: en las estrategias 1 a 28 son de 30 días (4 son 120 días, 10 son 300 días y 30 son 900 días); en las 29 a 36 son 6 ventanas de 35 días = 210 días; en las 37 a 48 y 51 a 58 son 30 ventanas de 30 días = 900 días; en las 59 a 75 son 60 ventanas de 30 días = 1800 días.
- **Neto** es el retorno neto de costos compuesto sobre todas las ventanas. **Rentabilidad anual** proyecta el neto a un año con `(1 + neto)^(365 / días de validación) - 1`; en las muestras cortas (4 o 6 ventanas) es una extrapolación ruidosa.
- **Break-even** es el costo máximo por lado, en bps, con el que el neto sigue siendo positivo; entre paréntesis, su múltiplo sobre el costo asumido. **Folds +** cuenta las ventanas con retorno estrictamente positivo (las ventanas sin operaciones no cuentan).
- **Aleatorio** es el percentil de la estrategia entre 200 sorteos de la misma señal con timing aleatorio. **DSR** es el Deflated Sharpe con los trials registrados en ese momento sobre el símbolo. **IC (t)** es el IC de rangos del ridge de línea base (diagnóstico de señal con intervalo HAC); `n/d` indica que el valor no está recogido.
- **Estado:** **inconclusa** si el neto es positivo pero falla algún criterio (o si no hay trades suficientes para evaluarla); **rechazada** si el neto es negativo con al menos 100 trades, o si es positivo pero no supera el control aleatorio al 95%. En las filas 49 y 50 cada celda da los valores de 5m / 15m / 1h.

**Criterios de rentabilidad** (fijados antes de correr y sin cambios): retorno neto positivo; al menos 100 trades; al menos 60% de ventanas positivas; break-even de al menos 2x el costo supuesto; Deflated Sharpe de al menos 0,95 con los trials acumulados; drawdown bajo el primer nivel de la escalera de riesgo; y superar al 95% de los sorteos aleatorios con las mismas salidas.

### Metodología y supuestos

| Ronda | Estrategias | Activo y datos | Validación | Costos por lado | Salidas |
|---|---|---|---|---|---|
| BTCUSDT (rondas 1 a 4) | 1 a 28 | Binance USD-M `aggTrades`, volumen real y lado agresor, 2023-10-01 a 2026-12-10 | 4 ventanas (15m), 10 ventanas (1h/4h) o 30 ventanas = 900 días (2024-05-09 a 2026-10-25) | Comisión 0 + 1,0 bps de half spread | Stop 2 ATR, objetivo 3 ATR y tiempo máximo propio; cuenta 10.000 USD, riesgo 1%, tope 25%, apalancamiento 10 |
| BTCUSDT (exploración) | 49 y 50 | Mismos datos y 30 ventanas; scripts propios sobre 5m / 15m / 1h | 30 ventanas = 900 días | Comisión 0 + 1,0 bps de half spread | 49: stop en la apertura de la envolvente, objetivo 2R, sin break-even ni tiempo. 50: stop 2 ATR, objetivo 4 ATR, break-even 2 ATR |
| LINKUSDT | 29 a 36 | Binance USD-M, velas de 4h con vista diaria cerrada (31 también en formación), datos desde 2025-10-01 | 6 ventanas de 35 días = 210 días (2026-02-03 a 2026-08-31) | Maker 2 / taker 5 bps + 1,0 bps de half spread estimado | Stop 2 ATR, objetivo 4 ATR, break-even 2 ATR |
| XAUUSDc | 37 a 44 | Dukascopy XAUUSD 1m en 4h (38 en 1h); volumen proxy `volume_ticks`; 41 usa EURUSDc solo como contexto | 30 ventanas = 900 días (2024-03-15 a 2026-08-31), datos desde 2022-09-01 | Maker 0,5 / taker 0,5 bps + 0,5 bps de half spread | Stop 2 ATR, objetivo 4 ATR, break-even 2 ATR; cuenta 22.484,66 USC = 224,85 USD, contrato 1,0 oz/lote, lote mínimo 0,01 |
| ETHUSDT | 45 a 48 | Binance `aggTrades` guardado como velas de 1m, en 1h; 45 y 46 usan BTCUSDT solo como contexto | 30 ventanas = 900 días (2024-05-09 a 2026-10-25), datos desde 2023-10-01 | Comisión 0 + 1,0 bps de half spread | Stop 2 ATR, objetivo 3 ATR; cuenta 10.000 USD, contrato Binance USD-M |
| EURUSDc | 51 a 58 | Dukascopy EURUSD 1m en 1h; volumen proxy `volume_ticks`; 57 usa XAUUSDc solo como contexto | 30 ventanas = 900 días (2024-03-15 a 2026-08-31), datos desde 2022-09-01 | Maker 0,25 / taker 0,25 bps + 0,25 bps de half spread | Stop 2 ATR, objetivo 4 ATR, break-even 2 ATR; cuenta 22.484,66 USC = 224,85 USD, contrato 1000 EUR/lote, lote mínimo 0,01 |
| USTECc | 59 a 66 | Nasdaq 100 CFD OTC (MT5 1m) en 15m (61 y 62 en 5m), solo sesión de contado de Nueva York (09:30-16:00) y plano a las 15:45; volumen de ticks | 60 ventanas = 1800 días (2021-07-12 a 2026-06-16), datos desde 2019-07-16 | Comisión 0 + 0,5 bps de half spread supuesto | Stop estructural (nivel de invalidación + 0,25 ATR), objetivo 2R, break-even 1R; cuenta 10.000 USD, riesgo 1%, tope 25%, apalancamiento 10 |
| USTECc SMC | 67 a 75 | Mismo esquema que 59 a 66; 67, 70, 71, 73, 74 y 75 en 5m; 68, 69 y 72 en 15m; 71 lee estructura de 1h; 75 usa US500c (MT5, 2019-07-16 a 2026-12-15) solo como contexto | Mismas 60 ventanas = 1800 días (2021-07-12 a 2026-06-16) | Comisión 0 + 0,5 bps de half spread supuesto | Stop estructural, objetivo 2R, break-even 1R; plano a las 15:45 |

- Todas las rondas usan walk-forward con entrenamiento de 60 días, ventanas de validación de 30 días y purga igual al horizonte de la etiqueta. Los holdouts están sellados y nunca se leyeron.
- La ejecución es a la apertura de la barra siguiente; si una barra toca stop y objetivo, gana el stop. No se modelan funding ni swaps. Los objetivos se llenan al tocarse sin costo ni cola, lo que favorece el resultado.
- El capital se reinicia en cada ventana y el drawdown reportado es el peor dentro de una ventana. El tope de concentración del 25% hace que el riesgo efectivo por operación sea menor que el 1% nominal.
- El DSR cuenta los backtests registrados por símbolo y mezcla en algunos casos Sharpe nativos por barra de cadencias distintas; no descuenta los runs de ridge, el ajuste previo de parámetros, las búsquedas no registradas ni las pruebas previas sobre activos correlacionados. El percentil aleatorio rota la señal sobre todas las velas de la ventana (incluidas horas cerradas) y puede reentrar tras una barrera, por lo que los percentiles altos de reglas de sesión están inflados.
- Los umbrales de algunas reglas se fijaron contando entradas en pre-validación sin leer retornos; la 43 y la 44 se preseleccionaron con simulaciones en entrenamiento. Esas búsquedas no están contadas en el DSR y hacen sus DSR optimistas.

## 2. Detalle de las estrategias

Cada ficha indica el activo, la temporalidad, la regla y el `run` que permite ubicarla en el registro del experimento.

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

### 45. `btc_led_eth_residual_catchup_1h`

- **Activo:** ETHUSDT perpetuo (BTCUSDT solo como contexto, no se opera)
- **Temporalidad:** 1h
- **Descripción:** ETH se pone al día con BTC: movimiento de BTC de 3 barras de al menos 1,5 ATR de BTC, con volumen de BTC de 3 barras de al menos 1,3 veces el de las 24 anteriores, mientras el residuo de ETH frente a su beta de 168 barras (estimada antes del movimiento) va al menos 0,5 ATR de ETH en contra; se opera ETH en la dirección de BTC. Stop 2 ATR, objetivo 3 ATR y 12 barras como máximo.
- **Run:** `6c33606a0c35`

### 46. `eth_idiosyncratic_flow_continuation_1h`

- **Activo:** ETHUSDT perpetuo (BTCUSDT solo como contexto)
- **Temporalidad:** 1h
- **Descripción:** Continuación del movimiento propio de ETH: residuo de 6 barras frente a su beta con BTC de al menos 1 ATR de ETH, expansión de volumen de ETH (6 barras frente a 48) al menos 1,2 veces la de BTC y desequilibrio del flujo agresor de ETH de 6 barras del mismo signo; se opera en la dirección del residuo. Stop 2 ATR, objetivo 3 ATR y 12 barras como máximo.
- **Run:** `8576a6954c92`

### 47. `intraday_momentum_us_session_1h`

- **Activo:** ETHUSDT perpetuo
- **Temporalidad:** 1h, con la vela diaria UTC en formación como vista superior
- **Descripción:** Momentum intradía hacia la sesión de EE.UU.: al cierre de la barra de las 14:00 UTC, si el día UTC en curso subió (bajó) al menos 0,5 ATR diarios desde la apertura, cierra en el 30% extremo de su rango en esa dirección y su volumen acumulado es al menos el promedio de 20 días prorrateado a la hora, se sigue la dirección del día hasta las 24:00 UTC (10 barras). Una operación al día como máximo; stop 2 ATR y objetivo 3 ATR.
- **Run:** `71a4594edb8c`

### 48. `flow_absorption_daily_trend_1h`

- **Activo:** ETHUSDT perpetuo
- **Temporalidad:** 1h, con la tendencia de las velas diarias cerradas
- **Descripción:** Absorción del flujo agresor a favor de la tendencia diaria: con la pendiente de 5 días de la EMA(20) diaria de al menos 0,5 ATR diarios, desequilibrio del flujo agresor de 6 barras de al menos 0,05 en contra de la tendencia y precio que cede como máximo 0,5 ATR en esas 6 barras; se opera con la tendencia, contra el flujo. Stop 2 ATR, objetivo 3 ATR y 12 barras como máximo.
- **Run:** `526ee9635c3f`

### 49. `engulfing_volume_candle_exits_btc`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 5m, 15m y 1h (tres variantes de la misma regla)
- **Descripción:** Regla propuesta por el usuario. Al cierre de una vela de color contrario a la anterior, cuyo cuerpo envuelve el cuerpo anterior y con más volumen que la anterior, se opera en la dirección de la envolvente. En 15m y 1h, además, la envolvente alcista debe cerrar en el máximo de la vela anterior o por encima, y la bajista en su mínimo o por debajo; la variante de 5m no exigía esa condición. Stop a la distancia del cuerpo de la envolvente (su apertura), objetivo al doble (RR 1:2), sin break-even ni salida por tiempo, una posición a la vez.
- **Run:** sin `run_log` del motor; script `backtest_engulfing.py` en la carpeta del experimento.

### 50. `volume_divergence_small_candle_btc`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 5m, 15m y 1h (tres variantes de la misma regla)
- **Descripción:** Regla propuesta por el usuario: divergencia en volumen (esfuerzo sin resultado). Al cierre de una vela con cuerpo mayor que cero y de como mucho 0,25 ATR(14), y con volumen de al menos el doble del promedio de las 20 velas anteriores, se opera en contra de su color: venta tras una vela alcista, compra tras una bajista. Salidas del perfil: stop 2 ATR, objetivo 4 ATR y break-even cuando el precio avanza 2 ATR a favor; sin salida por tiempo, una posición a la vez.
- **Run:** sin `run_log` del motor; script `backtest_volume_divergence.py` en la carpeta del experimento.

### 51. `eurusd_pivot_rejection_1h`

- **Activo:** EURUSDc (OTC CFD, Dukascopy 1m) — primera estrategia de la ronda EURUSDc del 2026-12-16
- **Temporalidad:** 1h (largo/corto, sesión 07:00-17:00 UTC)
- **Descripción:** Rechazo del pivote clásico del día hábil anterior (P, S1, R1): acercamiento de 6 barras de al menos 1,0 ATR hacia S1 (o R1), perforación y cierre de vuelta dentro de la banda en la mitad del rechazo con volumen de 1 barra >= su media de 24; estado largo/corto hasta el pivote central P o 6 barras operadas como máximo; stop 2 ATR y objetivo 4 ATR.
- **Run:** `9595964e1fb2`

### 52. `eurusd_london_fix_reversal_1h`

- **Activo:** EURUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 1h (largo/corto, decisión fija a las 15:00 UTC)
- **Descripción:** Reversión tras el movimiento previo al fix de Londres: desplazamiento acumulado de 3 barras de al menos 1,2 ATR que sigue en la última hora y volumen 3/24 >= 1,2; se opera el lado contrario durante 3 barras operadas fijas; stop 2 ATR y objetivo 4 ATR.
- **Run:** `c8b5f62661a9`

### 53. `eurusd_asia_williams_reversion_1h`

- **Activo:** EURUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 1h (largo/corto, sesión asiática 00:00-07:00 UTC)
- **Descripción:** Reversión en Asia con Williams %R(10) en extremo que gira (<= -80 y delta de 2 barras >= 5; espejo >= -20 y delta <= -5), con ATR(14) <= su media de 96 barras y volumen 3/24 <= 1,0; retención fija de 4 barras operadas; stop 2 ATR y objetivo 4 ATR.
- **Run:** `902bcf5cb9a1`

### 54. `eurusd_kama_efficiency_trend_1h`

- **Activo:** EURUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 1h con vista 4h cerrada (largo/corto, sesión 07:00-17:00 UTC)
- **Descripción:** Tendencia con Kaufman Adaptive Moving Average(10): cierre sobre la KAMA, pendiente de 3 barras > 0, efficiency ratio >= 0,25, cierre 4h cerrado sobre su EMA(20) con pendiente de 4 barras > 0 y volumen 3/24 >= 1,0 enganchan el estado; sale al cruzar KAMA o al girar pendiente o tendencia 4h; stop 2 ATR y objetivo 4 ATR.
- **Run:** `d78dd0988968`

### 55. `eurusd_vortex_trend_1h`

- **Activo:** EURUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 1h con vista 4h cerrada (largo/corto, sesión 07:00-17:00 UTC)
- **Descripción:** Cruce del Vortex Indicator(14): el spread VI+ - VI- cruza cero y se ensancha en 3 barras, con EMA(20) de 4h cerrada en el mismo sentido y pendiente de 4 barras positiva y volumen 3/24 >= 1,0; estado enganchado hasta cruce contrario o giro de la tendencia 4h; stop 2 ATR y objetivo 4 ATR.
- **Run:** `d2b826337f7c`

### 56. `eurusd_ultimate_oscillator_reversal_1h`

- **Activo:** EURUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 1h (largo/corto, sesión 07:00-17:00 UTC)
- **Descripción:** Reversión por agotamiento del Ultimate Oscillator (7/14/28): UO de hace dos barras <= 35 y giro al alza >= 5 puntos (espejo >= 65 y caída >= 5) con volumen 3/24 >= 1,0; retención fija de 4 barras operadas; stop 2 ATR y objetivo 4 ATR.
- **Run:** `92282a293a2f`

### 57. `eurusd_gold_dollar_driver_1h`

- **Activo:** EURUSDc (OTC CFD, Dukascopy 1m) con XAUUSDc como contexto cross-asset (no operado)
- **Temporalidad:** 1h (largo/corto, sesión 07:00-17:00 UTC)
- **Descripción:** Continuación EURUSD tras un movimiento de oro de 4 barras >= 1,5 ATR (oro fuerte = dólar débil), con correlación de retornos EURUSD-oro de 120 barras >= 0,2, correlación de 24 barras >= la de 120 y volumen EURUSD 3/24 >= 0,8; retención fija de 4 barras no solapadas; stop 2 ATR y objetivo 4 ATR.
- **Run:** `a65155c5faeb`

### 58. `eurusd_trix_momentum_1h`

- **Activo:** EURUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 1h con vista 4h cerrada (largo/corto, sesión 07:00-17:00 UTC)
- **Descripción:** Cruce de TRIX(15) sobre su línea de señal de 9 barras (espejo por debajo) con EMA(20) de 4h cerrada en el mismo sentido y pendiente de 4 barras favorable y volumen 3/24 >= 0,8; estado enganchado hasta cruce contrario o giro de la tendencia 4h; stop 2 ATR y objetivo 4 ATR.
- **Run:** `0d3b44f0e3df`

### 59. `orb_nasdaq_us_open_15m`

- **Activo:** USTECc (Nasdaq 100 CFD, Exness cuenta Cent, velas de 1 minuto exportadas de MT5) — primera estrategia de la ronda USTECc del 2026-12-17
- **Temporalidad:** 15m (largo/corto, sesión de contado de Nueva York)
- **Descripción:** Ruptura del rango de apertura (ORB): rango de la vela de 15m que abre a las 09:30 de Nueva York (sigue el horario de verano de EE.UU.); primer cierre de 15m por encima del máximo (o por debajo del mínimo) del rango entre las 10:00 y las 14:45, con volumen de ticks de la vela de apertura de al menos su media de 20 sesiones; una entrada al día, plano a las 15:45. Stop estructural en el extremo opuesto del rango de apertura más 0,25 ATR, objetivo 2R, break-even a 1R. La pidió el usuario en la sesión anterior y quedó pre-registrada sin correr; se adaptó al stop estructural antes de su primera corrida.
- **Run:** `b211504d70fd`

### 60. `gap_fade_thin_open_volume_15m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 15m (largo/corto, una decisión al día a las 09:45 de Nueva York)
- **Descripción:** Desvanecer el gap de apertura: gap desde el último cierre de contado hasta la apertura de las 09:30 de entre 0,15 y 0,60 veces el rango medio de contado de 20 sesiones, vela de apertura de 15m en contra del gap y volumen de ticks de esa vela por debajo de su media de 20 sesiones; se opera hacia el cierre anterior desde las 09:45. Stop estructural en el extremo de la vela de apertura del lado del gap más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `bf578ca49e7f`

### 61. `double_bottom_top_volume_neckline_5m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 5m (largo/corto, velas de contado de la sesión en curso)
- **Descripción:** Doble suelo y doble techo de Murphy dentro de la sesión: dos swings confirmados (2 velas a cada lado, conocidos solo al cerrar la segunda vela posterior) separados al menos 4 velas, a menos de 0,5 ATR entre sí, con línea de cuello a al menos 1,5 ATR y menos volumen de ticks en el segundo extremo; entrada en el primer cierre más allá de la línea de cuello con volumen por encima de la media del patrón, decisiones de 09:35 a 14:45, una al día. Stop estructural en el extremo del patrón más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45. Se pasó de 15m a 5m antes de correr (en 15m daba 29 entradas en 7 años).
- **Run:** `bbf8bb91ea43`

### 62. `rsi_divergence_swing_volume_5m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 5m (largo/corto, velas de contado de la sesión en curso)
- **Descripción:** Divergencia del RSI de Wilder(14), calculado sobre los cierres de contado: el segundo de dos swings confirmados de la sesión hace un nuevo extremo de precio con un RSI al menos 3 puntos mejor y menos volumen de ticks que el primero; entrada cuando la vela que confirma el swing cierra más allá del extremo opuesto de la vela del swing, decisiones de 09:35 a 14:45, una al día. Stop estructural en el extremo del segundo swing más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `d0629f63852d`

### 63. `gap_and_go_open_volume_confirmation_15m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 15m (largo/corto, una decisión al día a las 09:45 de Nueva York)
- **Descripción:** Seguir el gap confirmado: gap de al menos 0,20 veces el rango medio de contado de 20 sesiones, vela de apertura de 15m que extiende el gap y volumen de ticks de esa vela de al menos su media de 20 sesiones; se opera a favor del gap desde las 09:45. Stop estructural en el extremo de la vela de apertura opuesto al gap más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45. Lectura contraria a la 60 sobre otro conjunto de días.
- **Run:** `f2dba12bfa3e`

### 64. `session_vwap_trend_pullback_15m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 15m (largo/corto, velas de contado de la sesión en curso)
- **Descripción:** Retroceso al VWAP de sesión (anclado a las 09:30, ponderado por ticks) en días de tendencia: VWAP que sube al menos 0,2 ATR en la última hora, proporción neta de cierres de la sesión por encima de al menos 0,3, un toque del VWAP en las últimas 3 velas y una vela que cierra sobre el VWAP y sobre el máximo anterior con más volumen que la media de las 3 anteriores; decisiones de 10:45 a 14:45, una al día; espejo para cortos. Stop estructural en el mínimo (máximo) de las últimas 3 velas más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `1d756ab864e7`

### 65. `ema_cross_trend_volume_15m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 15m (largo/corto, medias sobre las velas de contado de las sesiones)
- **Descripción:** Cruce de la EMA de 9 sobre la de 21 velas de contado en el sentido de la pendiente de 4 velas de la EMA de 80 (unas tres sesiones), con volumen de ticks de la vela del cruce por encima de la media de las 20 velas de contado anteriores; decisiones de 10:00 a 14:45, una al día; espejo para cortos. Stop estructural en el mínimo (máximo) de las últimas 5 velas de contado de la sesión más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `1716c02511ff`

### 66. `prior_close_strength_continuation_15m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 15m (largo/corto, una decisión al día a las 09:45 de Nueva York)
- **Descripción:** Continuación del cierre fuerte: la sesión regular anterior cerró en el 20% superior (inferior) de su rango de contado con volumen de ticks de contado de al menos su media de 20 sesiones, y la vela de apertura de hoy cierra por encima (debajo) del último cierre de contado; se opera en ese sentido desde las 09:45. Stop estructural en el menor (mayor) entre el mínimo (máximo) de la vela de apertura y el cierre anterior, más 0,25 ATR; objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `c5de76d0e9ee`

### 67. `prior_day_sweep_choch_5m`

- **Activo:** USTECc (Nasdaq 100 CFD) — primera estrategia de la ronda Smart Money Concepts del 2026-12-17
- **Temporalidad:** 5m (largo/corto, velas de contado de la sesión en curso)
- **Descripción:** Barrido de la liquidez del día anterior con cambio de carácter (CHoCH): la sesión de contado opera por debajo del mínimo (por encima del máximo) de la sesión regular anterior y luego una vela de 5m cierra de vuelta dentro del rango anterior y por encima del último swing alto confirmado anterior al mínimo de la sesión (el último máximo descendente), con volumen de ticks por encima de la media de las 20 velas de contado previas; decisiones de 09:45 a 14:45, una al día; espejo para cortos. Stop estructural en el extremo de la sesión (el barrido) más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45. Primera estrategia de la ronda SMC.
- **Run:** `dfe4d30b47c3`

### 68. `bos_fvg_retrace_15m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 15m (largo/corto, estructura sobre las velas de contado de las sesiones)
- **Descripción:** Ruptura de estructura (BOS: primer cierre de contado por encima del último swing alto confirmado) en una vela de desplazamiento que deja un fair value gap de tres velas (mínimo de la tercera por encima del máximo de la primera), con volumen de ticks de la vela central por encima de su media de 20 velas; entrada en el primer retroceso al gap (dentro de 12 velas de la misma sesión) que cierra sin llenarlo; decisiones de 10:00 a 14:45, una al día; espejo para cortos. Stop estructural en el mínimo de la vela que lanzó el desplazamiento más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `26ebac6b531b`

### 69. `bos_order_block_retest_15m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 15m (largo/corto, estructura sobre las velas de contado de las sesiones)
- **Descripción:** Retest del order block: tras un BOS con volumen de ticks por encima de su media de 20 velas, el bloque es la última vela bajista de la sesión entre las 8 anteriores a la ruptura; entrada en el primer retorno al bloque (dentro de 16 velas) que cierra por encima de su mínimo; decisiones de 10:00 a 14:45, una al día; espejo para cortos. Stop estructural en el mínimo del bloque más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `08a319c70f24`

### 70. `equal_lows_highs_sweep_reversal_5m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 5m (largo/corto, velas de contado de la sesión en curso)
- **Descripción:** Barrido de mínimos (máximos) iguales: los dos últimos swings bajos confirmados de la sesión, separados al menos 4 velas, a menos de 0,15 ATR entre sí y sin nada más bajo entre ellos, forman un pool de liquidez; una vela que opera por debajo y un cierre de vuelta por encima en 3 velas, con volumen del barrido por encima de su media de 20 velas, dan la entrada; decisiones de 09:45 a 14:45, una al día; espejo para cortos. Stop estructural en el extremo del barrido más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45. Es la operación opuesta a la 61 (ruptura del doble suelo por la línea de cuello).
- **Run:** `e9e615eadfab`

### 71. `htf_bias_discount_choch_5m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 5m con estructura de 1h (largo/corto)
- **Descripción:** Entrada de arriba abajo: sesgo de 1h por estructura (alcista tras un cierre de 1h por encima del último swing alto confirmado, hasta que se pierde el swing bajo protegido que lo produjo), cierre de 5m en la mitad inferior (discount) del rango de 1h y un CHoCH de 5m (primer cierre sobre el último swing alto confirmado de la sesión) con volumen de ticks por encima de su media de 20 velas; decisiones de 09:45 a 14:45, una al día; espejo en premium con sesgo bajista. Stop estructural en el mínimo del retroceso de 5m del que sale el CHoCH más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45. Se pasó de 15m a 5m antes de correr (10 entradas en 15m).
- **Run:** `3e26038e85f9`

### 72. `inverse_fvg_reclaim_15m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 15m (largo/corto, velas de contado de la sesión en curso)
- **Descripción:** Fair value gap invertido: un gap bajista de tres velas con volumen de la vela central por encima de su media de 20 velas y, dentro de 16 velas de la misma sesión, un cierre por encima del techo del gap con volumen por encima de su media (el desequilibrio vendedor falló y el gap pasa a soporte); decisiones de 10:00 a 14:45, una al día; espejo para cortos con gaps alcistas. Stop estructural en el mínimo del movimiento fallido (desde la primera vela del gap hasta la entrada) más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `af2b60cd70ad`

### 73. `judas_swing_midnight_open_5m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 5m (largo/corto, primera hora y media de la sesión de contado)
- **Descripción:** Power of three con Judas swing: la sesión de contado opera por debajo del mínimo nocturno (00:00 a 09:30 de Nueva York) y luego una vela de 5m cruza de vuelta por encima de la apertura de medianoche con volumen de ticks por encima de su media de 20 velas; decisiones de 09:40 a 11:00, una al día; espejo para cortos sobre el máximo nocturno. Stop estructural en el extremo de la sesión más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `1d7881b592f9`

### 74. `silver_bullet_fvg_5m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 5m (largo/corto, ventana de 10:00 a 11:30 de Nueva York)
- **Descripción:** ICT Silver Bullet: el primer fair value gap de tres velas de 5m formado entre las 10:00 y las 11:00 con volumen de la vela central por encima de su media de 20 velas; entrada en el primer retroceso al gap que cierra sin llenarlo, hasta la vela que abre a las 11:25; un setup al día. Stop estructural en el extremo de la vela que lanzó el desplazamiento más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `f6124a924027`

### 75. `smt_divergence_sweep_reclaim_5m`

- **Activo:** USTECc (Nasdaq 100 CFD), con US500c (S&P 500 CFD, mismo bróker) solo como contexto
- **Temporalidad:** 5m (largo/corto, velas de contado de la sesión en curso)
- **Descripción:** Divergencia SMT (Smart Money Technique): USTECc opera por debajo de su último swing bajo confirmado de la sesión mientras US500c, en las mismas velas, se mantiene por encima de su propio mínimo de ese swing (el mínimo de US500c en las 5 velas alrededor del pivote): el Nasdaq barrió los stops y el S&P 500 no confirmó el nuevo mínimo. Entrada en el cierre de vuelta por encima del swing dentro de 3 velas, con el volumen de ticks del barrido por encima de su media de 20 velas; decisiones de 09:45 a 14:45, una al día; espejo para cortos. Stop estructural en el extremo del barrido más 0,25 ATR (mediana 0,93 ATR de 5m), objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `33493f2cfd9c`

## 3. Resumen y limitaciones

Ninguna de las 75 estrategias cumple los siete criterios. Las 16 inconclusas son la 1 (sin trades suficientes para evaluarla), 20, 23, 25, 29, 31, 32, 39 a 44, 47, 65 y 68; el resto quedaron rechazadas. Las candidatas más fuertes son la 44 (`gold_hma_trend_volume_4h`, 6 de 7, falla solo el DSR con 0,940), la 47 (`intraday_momentum_us_session_1h`, 6 de 7, DSR 0,797), las 20, 23 y 25 (6 de 7, fallan el DSR) y las 65 y 68 (5 de 7). Ninguna demuestra un edge operable: los límites principales son el Deflated Sharpe con muestras de 2,5 a 5 años, el porcentaje de ventanas positivas y el control aleatorio; en EURUSDc los costos consumen los brutos pequeños de las ocho reglas.

**Limitaciones principales**

- Cada ronda usa un solo activo, un solo proveedor de datos y un solo período de validación; en oro el período 2024-2026 estuvo dominado por una tendencia alcista y las reglas positivas son long-only. Los resultados no son comparables uno a uno entre rondas con distinto esquema de salidas (ATR frente a stop estructural y 2R).
- Los costos son supuestos: el spread real del bróker no se midió en la mayoría de los casos, no se modelan funding ni swaps y los objetivos se llenan al tocarse sin slippage.
- El volumen de XAUUSDc, EURUSDc y USTECc es un proxy de ticks (`volume_ticks`), no volumen real negociado, y puede distorsionar las features de volumen y el VWAP.
- Las definiciones de los conceptos SMC son una lectura causal propia entre varias posibles; cada definición alternativa sería otro trial. En USTECc, el objetivo de 2R casi nunca se alcanza antes del cierre y el resultado depende más de la dirección hasta las 15:45 que de la relación 1:2.
- Los resultados valen solo para las ventanas de validación; los holdouts siguen sellados y solo se evaluarían una vez, con el pipeline congelado, si se piden.

**Próximos pasos:** medir el spread real y repetir el barrido de costos; modelar funding y swaps; y probar las candidatas congeladas en datos nuevos, con el número de trials declarado de antemano, sin reajustar umbrales sobre estas ventanas.
