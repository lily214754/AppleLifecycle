| Method | FC | SS | ACC | Core coverage | Complete core answers | Core-contradicted answers |
|---|---|---|---|---|---|---|
| AgriGPT | 0.834 | 0.708 | 0.796 | 56.5% | 80 | 17 |
| GPT-5-mini | 0.595 | 0.644 | 0.610 | 51.5% | 68 | 31 |
| GPT-5-mini + Lifecycle KB | 0.848 | 0.707 | 0.805 | 62.2% | 97 | 4 |
| DeepSeek-V4-Pro | 0.641 | 0.680 | 0.653 | 56.2% | 76 | 24 |
| DeepSeek-V4-Pro + Lifecycle KB | 0.870 | 0.702 | 0.820 | 62.2% | 103 | 9 |
| Claude Opus 5.5 | 0.695 | 0.670 | 0.687 | 68.7% | 118 | 21 |
| Claude Opus 5.5 + Lifecycle KB | 0.905 | 0.721 | 0.850 | 65.9% | 109 | 7 |

| Δ with Lifecycle KB (same LLM) | ΔFC | ΔSS | ΔACC | Δcore coverage | Δcomplete | Δcontradicted | paired ΔACC (se) | questions better / worse |
|---|---|---|---|---|---|---|---|---|
| GPT-5-mini + Lifecycle KB − GPT-5-mini | +0.252 | +0.063 | +0.196 | +10.7% | +29 | -27 (-87.1%) | +0.196 (0.015) | 206 / 30 |
| DeepSeek-V4-Pro + Lifecycle KB − DeepSeek-V4-Pro | +0.230 | +0.022 | +0.167 | +5.9% | +27 | -15 (-62.5%) | +0.167 (0.011) | 220 / 16 |
| Claude Opus 5.5 + Lifecycle KB − Claude Opus 5.5 | +0.211 | +0.051 | +0.163 | -2.8% | -9 | -14 (-66.7%) | +0.163 (0.009) | 227 / 9 |
