import os
import atexit
import datetime

from dotenv import load_dotenv
from sqlalchemy import DateTime, String, Integer, Text, func
from sqlalchemy.engine import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase, MappedColumn, mapped_column

load_dotenv()

POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_HOST = os.getenv("POSTGRES_HOST")
POSTGRES_DB = os.getenv("POSTGRES_DB")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DSN = (
    f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@"
    f"{POSTGRES_HOST}:{POSTGRES_PORT}/"
    f"{POSTGRES_DB}"
)

engine = create_engine(POSTGRES_DSN)
atexit.register(engine.dispose)
Session = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


class Advertisement(Base):
    __tablename__ = 'advertisements'

    id: MappedColumn[int] = mapped_column(Integer, primary_key=True)
    title: MappedColumn[str] = mapped_column(String, unique=True, nullable=False)
    description: MappedColumn[str] = mapped_column(Text, nullable=False)
    created_at: MappedColumn[datetime.datetime] = mapped_column(DateTime, default=func.now(), nullable=False)
    owner: MappedColumn[str] = mapped_column(String, nullable=False)

    @property
    def id_dict(self):
        return {'id': self.id}


    @property
    def dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'created_at': int(self.created_at.timestamp()),
            'owner': self.owner
        }


Base.metadata.create_all(bind=engine)
