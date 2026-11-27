"""
mongo_demo.py - the MongoDB aggregation run from Python with pymongo.
Prerequisite: lab_reports imported (see mongo/01_import_and_indexes.js)
    python python/mongo_demo.py
"""
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
col = client[os.getenv("MONGO_DB", "medicore")]["lab_reports"]

pipeline = [
    {"$group": {
        "_id": {"department": "$department",
                "month": {"$dateToString": {"format": "%Y-%m", "date": "$test_date"}}},
        "report_count": {"$sum": 1},
        "avg_result": {"$avg": "$numeric_result"}}},
    {"$sort": {"_id.department": 1, "_id.month": 1}},
]
rows = [{"department": r["_id"]["department"], "month": r["_id"]["month"],
         "report_count": r["report_count"],
         "avg_result": round(r["avg_result"], 2) if r["avg_result"] is not None else None}
        for r in col.aggregate(pipeline)]
print(pd.DataFrame(rows).to_string(index=False))
