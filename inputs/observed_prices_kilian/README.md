# Observed prices and CPI from Kilian (PIK cloud share)

Source: https://cloud.pik-potsdam.de/index.php/s/qBwYA4mkAQE45ER  
Pulled 2026-11-24. Share folder name `input_4mjp`.

| file | role |
|---|---|
| `historical_CPI-U.csv` | US CPI-U deflator (`year,month,cpi`) |
| `historical_rice_thai_price_based_on_cmo_calendar_year.csv` | Thai 5% rice, World Bank CMO, `$/mt` |
| `historical_corn_price_based_on_cmo_calendar_year.csv` | US maize |
| `historical_soybean_price_based_on_cmo_calendar_year.csv` | soybeans |

No wheat (US HRW) price series was in this share. The share also holds Agrimate
input CSVs (food balance, trade, harvest, restrictions) already mirrored under
`/Users/mjp38/GitHub/agrimate/data/gate0_v2/inputs_kilian_2026-11-18/`.
