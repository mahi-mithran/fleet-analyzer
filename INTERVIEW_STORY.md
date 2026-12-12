# My Fleet Analyzer story

I'm an M.Sc. Data Science student interested in automotive analytics. I saw that Arval's Asset Valuation Analyst role involves servicing, repair and tyre data, so I built Fleet Analyzer to practise on real fleet records.

I used a 5,000-row sample of City of Cincinnati maintenance work orders. The cost columns were misaligned, so I left them out rather than report unreliable figures.

I cleaned the data with Python, leaving 4,999 records, analysed it in SQLite, and built a Python dashboard and an Excel report.

Repairs made up 77% of orders, and about 34% of finished preventive jobs were completed after their due date. Among larger locations, this ranged from 5% to 54%. I would ask Operations why, because the data doesn't say.

The project can't set cost budgets yet. Next, I would get reliable cost and vehicle model data.
