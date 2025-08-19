from app.core.db import Base, engine, ensure_pgvector_index
from app.models import Document, Chunk
def main():
    Base.metadata.create_all(bind=engine)
    ensure_pgvector_index()
if __name__ == "__main__":
    main()
