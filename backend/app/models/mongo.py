from bson import ObjectId
from fastapi import HTTPException, status


def object_id(value: str) -> ObjectId:
    if not ObjectId.is_valid(value):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid resource id")
    return ObjectId(value)


def serialize_doc(document: dict | None) -> dict | None:
    if document is None:
        return None
    document = dict(document)
    document["id"] = str(document.pop("_id"))
    return document
