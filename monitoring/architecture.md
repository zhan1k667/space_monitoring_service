# Архитектура проекта

```text
NASA NeoWs API ─────┐
                    ├─ collectors.py ─ service.py ─ SQLite
Wikipedia HTML ─────┘                         │
                                              ├─ analysis.py ─ pandas
                                              │                └─ matplotlib
                                              └─ cli.py (argparse)
```

`collectors.py` получает и проверяет внешние данные. `database.py` отвечает за SQLite и миграции.
`service.py` объединяет сбор и сохранение. `analysis.py` выполняет расчёты и строит графики.
`cli.py` предоставляет команды пользователю.
