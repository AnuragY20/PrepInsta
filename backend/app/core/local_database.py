import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from bson import ObjectId
from pymongo.errors import DuplicateKeyError


class LocalCursor:
    def __init__(self, documents: list[dict[str, Any]]) -> None:
        self.documents = documents

    def sort(self, key_or_list: Any, direction: int | None = None) -> "LocalCursor":
        if isinstance(key_or_list, list):
            key, direction = key_or_list[0]
        else:
            key = key_or_list
        reverse = direction == -1
        self.documents.sort(key=lambda item: item.get(key, ""), reverse=reverse)
        return self

    def limit(self, count: int) -> "LocalCursor":
        self.documents = self.documents[:count]
        return self

    def __aiter__(self) -> "LocalCursor":
        self.index = 0
        return self

    async def __anext__(self) -> dict[str, Any]:
        if self.index >= len(self.documents):
            raise StopAsyncIteration
        item = self.documents[self.index]
        self.index += 1
        return item


class LocalCollection:
    def __init__(self, database: "LocalDatabase", name: str) -> None:
        self.database = database
        self.name = name

    async def create_index(self, *args: Any, **kwargs: Any) -> None:
        return None

    async def insert_one(self, document: dict[str, Any]) -> SimpleNamespace:
        if self.name == "users" and any(item.get("email") == document.get("email") for item in self.database.data["users"]):
            raise DuplicateKeyError("email already exists")
        document = self.database.encode_document(document)
        document["_id"] = str(ObjectId())
        self.database.data[self.name].append(document)
        self.database.flush()
        return SimpleNamespace(inserted_id=ObjectId(document["_id"]))

    async def find_one(self, query: dict[str, Any], sort: list[tuple[str, int]] | None = None) -> dict[str, Any] | None:
        matches = [item for item in self.database.data[self.name] if self.database.matches(item, query)]
        if sort:
            key, direction = sort[0]
            matches.sort(key=lambda item: item.get(key, ""), reverse=direction == -1)
        return self.database.decode_document(matches[0]) if matches else None

    def find(self, query: dict[str, Any]) -> LocalCursor:
        matches = [self.database.decode_document(item) for item in self.database.data[self.name] if self.database.matches(item, query)]
        return LocalCursor(matches)

    async def update_one(self, query: dict[str, Any], update: dict[str, Any]) -> SimpleNamespace:
        for item in self.database.data[self.name]:
            if self.database.matches(item, query):
                item.update(self.database.encode_document(update.get("$set", {})))
                self.database.flush()
                return SimpleNamespace(modified_count=1)
        return SimpleNamespace(modified_count=0)


class LocalDatabase:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.data = self.load()
        self.users = LocalCollection(self, "users")
        self.resumes = LocalCollection(self, "resumes")
        self.interviews = LocalCollection(self, "interviews")
        self.contact_messages = LocalCollection(self, "contact_messages")

    def load(self) -> dict[str, list[dict[str, Any]]]:
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            for collection in ["users", "resumes", "interviews", "contact_messages"]:
                data.setdefault(collection, [])
            return data
        data = {"users": [], "resumes": [], "interviews": [], "contact_messages": []}
        return data

    def flush(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2, default=str), encoding="utf-8")

    def encode_document(self, document: dict[str, Any]) -> dict[str, Any]:
        encoded = dict(document)
        for key, value in encoded.items():
            if isinstance(value, ObjectId):
                encoded[key] = str(value)
            elif hasattr(value, "isoformat"):
                encoded[key] = value.isoformat()
        return encoded

    def decode_document(self, document: dict[str, Any]) -> dict[str, Any]:
        decoded = dict(document)
        if "_id" in decoded:
            decoded["_id"] = ObjectId(decoded["_id"])
        return decoded

    def matches(self, document: dict[str, Any], query: dict[str, Any]) -> bool:
        for key, expected in query.items():
            expected_value = str(expected) if isinstance(expected, ObjectId) else expected
            if document.get(key) != expected_value:
                return False
        return True
