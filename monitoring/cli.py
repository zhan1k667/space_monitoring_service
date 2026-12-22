import argparse
import logging
from pathlib import Path
from monitoring.config import load_config
from monitoring.database import connect,migrate,add_object
from monitoring.service import update_data
from monitoring.analysis import load_frame,summary,create_charts,analyze

def main():
    parser=argparse.ArgumentParser(description="Сервис мониторинга космических данных")
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("init")
    add=sub.add_parser("add-object"); add.add_argument("code"); add.add_argument("name")
    for command in ("update","report","chart","export","list","help"):
        sub.add_parser(command)
    args=parser.parse_args(); logging.basicConfig(level=logging.INFO)
    config=load_config(); db=connect(config["database"]); migrate(db)
    if args.command=="init":
        print("База создана, миграции применены.")
    elif args.command=="add-object":
        add_object(db,args.code,args.name); print("Объект добавлен.")
    elif args.command=="update":
        count,errors=update_data(db,config); print("Сохранено записей:",count)
        for error in errors: print("ОШИБКА:",error)
    elif args.command=="report":
        frame=analyze(load_frame(db)); print(summary(frame))
        if not frame.empty: print(frame.tail(10).to_string(index=False))
    elif args.command=="chart":
        print("Графики:",*[str(p) for p in create_charts(load_frame(db),config["output_dir"])])
    elif args.command=="export":
        Path(config["output_dir"]).mkdir(exist_ok=True)
        target=Path(config["output_dir"])/"space_observations.csv"
        load_frame(db).to_csv(target,index=False,encoding="utf-8-sig"); print(target)
    elif args.command=="list":
        for row in db.execute("SELECT code,name FROM monitored_objects"):
            print(row["code"],"—",row["name"])
    elif args.command=="help": parser.print_help()
    db.close()
