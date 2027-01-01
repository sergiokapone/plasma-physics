# Діагностика плазми: статус і конвенції

План: `PlasmaBook_diagnostics_recommendations.md`.

## Стан на 2027-01-01: ГОТОВО у 12 із 13 розділів (усі розділи 1–12; вступний розд. 0 без діагностики)
Блоки «Як це вимірюють: …» стоять наприкінці теорії кожного розділу, перед «Задачі».

| Розд. | Метод | Мітка секції |
|---|---|---|
| 1 Basics | зонд Ленгмюра, подвійний зонд | `sec:bohm-sheath` (`eq:double-probe`) |
| 2 Waves | інтерферометрія, рефлектометрія (еталон) | `sec:wave-diagnostics` |
| 3 Motion | аналізатор енергій (RFA), ECE | `sec:motion-diagnostics` |
| 4 Collisions | $T_e$ з опору, допплерівське й штарківське розширення | `sec:collision-diagnostics` |
| 5 Fluid | магнітні вимірювання (пояс Роговського, діамагнітна петля) | `sec:magnetic-diagnostics` |
| 6 LinearWaves | обертання Фарадея | `sec:faraday-diagnostics` |
| 7 Kinetics | томсонівське розсіяння (некогерентне й колективне) | `sec:thomson` |
| 8 Instability | котушки Мірнова, м'який рентген | `sec:instability-diagnostics` |
| 9 Confinement | магнітна реконструкція рівноваги, MSE | `sec:equilibrium-diagnostics` |
| 10 Fusion | нейтронна діагностика (вихід і допплерівська ширина D--T) | `sec:fusion-diagnostics` |
| 11 Discharge | ОЕС / актинометрія, ВЧ-компенсований зонд (Дрювестейн), зонд-«шпилька» | `sec:discharge-diagnostics` |
| 12 Scales | зведена таблиця «масштаб — метод» (охоплює всі розд. 1–11) | `sec:scales-diagnostics` |

Лабораторні до діагностик: див. `STATUS_sims.md` (зонд, інтерферометрія/рефлектометрія, дзеркало, хвилі, дебаївський шар).

## Конвенції
- Заголовок «Як це вимірюють: …»; наприкінці теорії, перед «Задачі».
- СГС (гауссова), $k_{\mathrm B}=1$; десяткова кома `{,}`, `\enquote{}`, `\emphx{}`, `§\,\ref{}` для параграфів і `розд.~\ref{}` для розділів.
- Мітки унікальні по всій книзі; функції PGF/TikZ унікальні в межах книги.
- Таблиці — лише `platbl`/`longtblr`.
- Редагувати `edit_file`/`write_file`, **не** bash heredoc/sed.
- Числові оцінки перераховувати скриптом Python перед вписуванням.
- Збірка — `pwsh -NoProfile -File build.ps1` (LuaLaTeX + Biber); перевіряти `main.log` (0 errors, 0 undefined, 0 duplicate destinations, 0 Overfull > 10 pt).
