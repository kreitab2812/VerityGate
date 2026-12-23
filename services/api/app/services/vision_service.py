from qdrant_client import QdrantClient

from app.core.config import settings


def find_face(image_path: str, threshold: float | None = None):
    from deepface import DeepFace

    faces = DeepFace.represent(
        img_path=image_path,
        model_name="ArcFace",
        detector_backend="retinaface",
        enforce_detection=True,
    )
    if len(faces) != 1:
        raise ValueError("Expected exactly one face")

    client = QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
    try:
        return client.search(
            collection_name="attendees",
            query_vector=faces[0]["embedding"],
            limit=1,
            score_threshold=threshold,
        )
    finally:
        client.close()
