# Сервис мониторинга космических данных

Учебный проект по теме «Космос». Сервис собирает и анализирует:
1. **NASA NeoWs API** — сближения околоземных астероидов с Землёй.
2. **HTML-таблицу Wikipedia** — список космических запусков за выбранный год.

Данные сохраняются в SQLite. Pandas используется для анализа частоты сближений, размеров астероидов и количества запусков. Matplotlib строит три графика.

## Установка (Windows / VS Code)
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Запуск
```bash
python -m monitoring init
python -m monitoring add-object asteroid "Near-Earth asteroids"
python -m monitoring add-object launches "Space launches"
python -m monitoring update
python -m monitoring report
python -m monitoring chart
python -m monitoring export
```

NASA API по умолчанию использует `DEMO_KEY`, у которого есть ограничения. Для более частого использования создай бесплатный ключ на https://api.nasa.gov/ и укажи его в `config.json` в поле `nasa_api_key`.

## Команды
- `init` — создать базу и применить миграции.
- `add-object CODE NAME` — добавить объект мониторинга.
- `update` — получить данные из NASA API и HTML-таблицы.
- `report` — показать сводку и результаты анализа.
- `chart` — построить три графика в `output/`.
- `export` — сохранить данные в CSV.
- `list` — показать объекты.
- `help` — справка.

## Что анализируется
- количество сближений астероидов по датам;
- максимальный диаметр астероидов;
- потенциально опасные астероиды (флаг NASA);
- количество космических запусков по государствам/операторам (если столбец присутствует в таблице).

## База данных
Четыре связанные таблицы: `monitored_objects`, `sources`, `collection_runs`, `observations`. Изменения структуры оформлены SQL-миграциями в `monitoring/migrations/`.

## Тесты
```bash
pytest --cov=monitoring --cov-report=term-missing
```

## Docker
```bash
docker compose build
docker compose run --rm monitor
```

## История Git
Делай коммиты после крупных этапов, не после каждого файла:
1. `chore: create project structure`
2. `feat: add NASA asteroid API collector`
3. `feat: add launch table collector and database`
4. `feat: add analysis and charts`
5. `feat: add CLI`
6. `test: add automated tests`
7. `docs: add project documentation`
