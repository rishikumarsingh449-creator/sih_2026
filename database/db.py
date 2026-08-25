"""
Database connection module for TravelMate.
Supports standard PyMongo connection (MongoDB Atlas / Local MongoDB)
with a built-in fallback JSON document store so the application runs
reliably during hackathon demonstrations without requiring a running mongod service.
"""

import os
import re
import time
import json
import logging
from pathlib import Path
from bson import ObjectId
from datetime import datetime
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

# Explicitly load .env from project root directory regardless of current working directory
_ROOT_DIR = Path(__file__).resolve().parent.parent
_ENV_PATH = _ROOT_DIR / ".env"
if _ENV_PATH.exists():
    load_dotenv(dotenv_path=_ENV_PATH, override=True)
else:
    load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TravelMate.DB")

_db_instance = None
_client_instance = None
_is_real_mongo = False


class LocalCollection:
    """A lightweight in-memory and JSON-persisted collection mimicking PyMongo API."""

    def __init__(self, name, data_dir):
        self.name = name
        self.data_dir = data_dir
        self.file_path = os.path.join(data_dir, f"{name}.json")
        self.docs = []
        self._load()

    def _load(self):
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    raw_docs = json.load(f)
                    for doc in raw_docs:
                        if "_id" in doc and isinstance(doc["_id"], str):
                            try:
                                doc["_id"] = ObjectId(doc["_id"])
                            except Exception:
                                pass
                    self.docs = raw_docs
            except Exception as e:
                logger.warning(f"Error loading {self.file_path}: {e}")
                self.docs = []
        else:
            self.docs = []

    def _save(self):
        try:
            os.makedirs(self.data_dir, exist_ok=True)
            serializable = []
            for doc in self.docs:
                clean_doc = {}
                for k, v in doc.items():
                    if isinstance(v, ObjectId):
                        clean_doc[k] = str(v)
                    elif isinstance(v, datetime):
                        clean_doc[k] = v.isoformat()
                    else:
                        clean_doc[k] = v
                serializable.append(clean_doc)
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(serializable, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error saving {self.file_path}: {e}")

    def _match_filter(self, doc, query):
        if not query:
            return True
        for key, value in query.items():
            if key == "$or":
                sub_matches = [self._match_filter(doc, sub_q) for sub_q in value]
                if not any(sub_matches):
                    return False
                continue

            doc_val = doc.get(key)

            if isinstance(value, dict):
                # Handle operators like $in, $regex, $gte, $lte, $eq, $ne
                if "$in" in value:
                    in_list = [str(x) for x in value["$in"]]
                    if isinstance(doc_val, list):
                        if not any(str(item) in in_list for item in doc_val):
                            return False
                    elif str(doc_val) not in in_list:
                        return False
                if "$regex" in value:
                    pattern = value["$regex"]
                    options = value.get("$options", "")
                    flags = re.IGNORECASE if "i" in options else 0
                    if not doc_val or not re.search(pattern, str(doc_val), flags):
                        return False
                if "$gte" in value:
                    try:
                        if doc_val is None or float(doc_val) < float(value["$gte"]):
                            return False
                    except (ValueError, TypeError):
                        return False
                if "$lte" in value:
                    try:
                        if doc_val is None or float(doc_val) > float(value["$lte"]):
                            return False
                    except (ValueError, TypeError):
                        return False
                if "$ne" in value:
                    if str(doc_val) == str(value["$ne"]):
                        return False
            else:
                # Direct equality check (handles ObjectId or string comparison)
                if isinstance(value, ObjectId) or isinstance(doc_val, ObjectId):
                    if str(doc_val) != str(value):
                        return False
                elif isinstance(doc_val, list):
                    # Value in list
                    if isinstance(value, str):
                        if not any(str(x).lower() == value.lower() for x in doc_val):
                            return False
                    elif value not in doc_val:
                        return False
                elif isinstance(value, str) and isinstance(doc_val, str):
                    if doc_val.strip().lower() != value.strip().lower():
                        return False
                else:
                    if doc_val != value:
                        return False
        return True

    def find(self, query=None, projection=None):
        query = query or {}
        matched = [dict(d) for d in self.docs if self._match_filter(d, query)]
        return LocalCursor(matched, projection)

    def find_one(self, query=None, projection=None):
        cursor = self.find(query, projection)
        results = list(cursor)
        return results[0] if results else None

    def insert_one(self, doc):
        doc_copy = dict(doc)
        if "_id" not in doc_copy or not doc_copy["_id"]:
            doc_copy["_id"] = ObjectId()
        elif isinstance(doc_copy["_id"], str):
            try:
                doc_copy["_id"] = ObjectId(doc_copy["_id"])
            except Exception:
                pass
        self.docs.append(doc_copy)
        self._save()

        class InsertResult:
            def __init__(self, inserted_id):
                self.inserted_id = inserted_id

        return InsertResult(doc_copy["_id"])

    def insert_many(self, docs):
        inserted_ids = []
        for d in docs:
            res = self.insert_one(d)
            inserted_ids.append(res.inserted_id)

        class InsertManyResult:
            def __init__(self, ids):
                self.inserted_ids = ids

        return InsertManyResult(inserted_ids)

    def update_one(self, query, update_spec):
        for i, d in enumerate(self.docs):
            if self._match_filter(d, query):
                updated_doc = dict(d)
                if "$set" in update_spec:
                    for k, v in update_spec["$set"].items():
                        updated_doc[k] = v
                if "$inc" in update_spec:
                    for k, v in update_spec["$inc"].items():
                        updated_doc[k] = updated_doc.get(k, 0) + v
                if "$push" in update_spec:
                    for k, v in update_spec["$push"].items():
                        if k not in updated_doc or not isinstance(updated_doc[k], list):
                            updated_doc[k] = []
                        updated_doc[k].append(v)
                self.docs[i] = updated_doc
                self._save()

                class UpdateResult:
                    matched_count = 1
                    modified_count = 1

                return UpdateResult()

        class UpdateResultZero:
            matched_count = 0
            modified_count = 0

        return UpdateResultZero()

    def delete_one(self, query):
        for i, d in enumerate(self.docs):
            if self._match_filter(d, query):
                del self.docs[i]
                self._save()

                class DeleteResult:
                    deleted_count = 1

                return DeleteResult()

        class DeleteResultZero:
            deleted_count = 0

        return DeleteResultZero()

    def delete_many(self, query):
        original_count = len(self.docs)
        self.docs = [d for d in self.docs if not self._match_filter(d, query)]
        deleted = original_count - len(self.docs)
        if deleted > 0:
            self._save()

        class DeleteResultMany:
            deleted_count = deleted

        return DeleteResultMany()

    def count_documents(self, query=None):
        query = query or {}
        return len([d for d in self.docs if self._match_filter(d, query)])

    def distinct(self, key, query=None):
        query = query or {}
        values = set()
        for d in self.docs:
            if self._match_filter(d, query):
                val = d.get(key)
                if isinstance(val, list):
                    for item in val:
                        values.add(item)
                elif val is not None:
                    values.add(val)
        return list(values)


class LocalCursor:
    """Cursor that supports sort(), limit(), skip(), and iteration."""

    def __init__(self, docs, projection=None):
        self.docs = docs
        self.projection = projection

    def sort(self, key_or_list, direction=1):
        if isinstance(key_or_list, list):
            for k, d in reversed(key_or_list):
                reverse = d < 0
                self.docs.sort(key=lambda x: (x.get(k) is None, x.get(k, "")), reverse=reverse)
        else:
            reverse = direction < 0
            self.docs.sort(key=lambda x: (x.get(key_or_list) is None, x.get(key_or_list, "")), reverse=reverse)
        return self

    def limit(self, n):
        if n is not None:
            self.docs = self.docs[:n]
        return self

    def skip(self, n):
        if n is not None:
            self.docs = self.docs[n:]
        return self

    def __iter__(self):
        return iter(self._docs)

    def __getitem__(self, item):
        return self._docs[item]

    def __len__(self):
        return len(self._docs)

    def sort(self, key, direction=1):
        reverse = (direction == -1)
        try:
            self._docs.sort(key=lambda x: str(x.get(key, "")), reverse=reverse)
        except Exception:
            pass
        return self

    def limit(self, n):
        self._docs = self._docs[:n]
        return self

    def skip(self, n):
        self._docs = self._docs[n:]
        return self


class LocalDatabase:
    """Simulates a MongoDB Database for local file-backed persistence."""

    def __init__(self, data_dir):
        self.data_dir = data_dir
        self.name = "travelmate_local_db"
        self._collections = {}

    def __getitem__(self, name):
        if name not in self._collections:
            self._collections[name] = LocalCollection(name, self.data_dir)
        return self._collections[name]

    def __getattr__(self, name):
        return self[name]

    def list_collection_names(self):
        if not os.path.exists(self.data_dir):
            return []
        files = os.listdir(self.data_dir)
        return [f[:-5] for f in files if f.endswith(".json")]


def init_db(app=None, max_retries=3):
    """
    Initializes connection to MongoDB or falls back to local JSON store.
    Includes retry logic for remote Atlas DNS resolution.
    """
    global _db_instance, _client_instance, _is_real_mongo

    if _db_instance is not None and _is_real_mongo:
        return _db_instance

    # Explicitly reload .env in case it was updated
    if _ENV_PATH.exists():
        load_dotenv(dotenv_path=_ENV_PATH, override=True)

    mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/travelmate_db")
    is_remote = ("mongodb+srv://" in mongo_uri or "mongodb.net" in mongo_uri)
    timeout_ms = 12000 if is_remote else 3000

    for attempt in range(1, max_retries + 1):
        try:
            # Connect to MongoDB client with sufficient timeout for Atlas replica sets
            client = MongoClient(
                mongo_uri,
                serverSelectionTimeoutMS=timeout_ms,
                connectTimeoutMS=timeout_ms,
                socketTimeoutMS=15000,
                retryWrites=True
            )
            # Test connection by pinging admin database
            client.admin.command("ping")

            # Determine database name from default URI or extract
            db_name = "travelmate_db"
            try:
                default_db = client.get_default_database()
                if default_db is not None and default_db.name:
                    db_name = default_db.name
            except Exception:
                if "/" in mongo_uri and not mongo_uri.endswith("/"):
                    potential_name = mongo_uri.split("/")[-1].split("?")[0]
                    if potential_name:
                        db_name = potential_name

            _client_instance = client
            _db_instance = client[db_name]
            _is_real_mongo = True
            logger.info(f"Successfully connected to MongoDB Server at {mongo_uri} (DB: {db_name})")
            print(f"\n=======================================================")
            print(f"[DATABASE SUCCESS] Connected to MongoDB Atlas: {db_name}")
            print(f"=======================================================\n")
            return _db_instance
        except (ConnectionFailure, ServerSelectionTimeoutError, Exception) as e:
            if 'client' in locals():
                try:
                    client.close()
                except Exception:
                    pass
            if attempt < max_retries and is_remote:
                print(f"[DATABASE RETRY] Attempt {attempt} to connect to Atlas failed ({e}), retrying...")
                time.sleep(1)
                continue
            else:
                logger.warning(
                    f"Could not connect to MongoDB server ({e}). "
                    f"Using resilient local Document Store in database/data/ for hackathon demo."
                )
                print(f"\n[DATABASE WARNING] Using local document store (database/data/) - MongoDB connection failed ({e})\n")
                base_dir = os.path.dirname(os.path.abspath(__file__))
                data_dir = os.path.join(base_dir, "data")
                os.makedirs(data_dir, exist_ok=True)
                _db_instance = LocalDatabase(data_dir)
                _is_real_mongo = False
                return _db_instance

    return _db_instance


def get_db():
    """Returns the active database instance."""
    global _db_instance
    if _db_instance is None:
        return init_db()
    return _db_instance


def is_connected_to_real_mongo():
    """Returns True if connected to a live MongoDB instance."""
    global _is_real_mongo
    return _is_real_mongo


def to_object_id(id_val):
    """Safely converts string or ObjectId to ObjectId."""
    if not id_val:
        return None
    if isinstance(id_val, ObjectId):
        return id_val
    try:
        return ObjectId(str(id_val))
    except Exception:
        return id_val
