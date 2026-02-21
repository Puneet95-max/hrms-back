from bson import ObjectId


def serialize_doc(doc: dict | None) -> dict | None:
    """Convert MongoDB document _id (ObjectId) to string for JSON serialization."""
    if doc is None:
        return None
    doc = dict(doc)
    if "_id" in doc and doc["_id"] is not None:
        doc["_id"] = str(doc["_id"])
    return doc
