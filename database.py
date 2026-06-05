

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-b851ff5e6a8140a4b9e1a63d20f0af10-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA2NzE0MjUsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU5ODQ5LWEwMDEtN2VjMi1hMmE5LTJmY2NhZjJmMzVmOCJdfSwicnciOnsibnMiOlsiMDE5ZTk4NDktYTAwMS03ZWMyLWEyYTktMmZjY2FmMmYzNWY4Il19fSwicmlkIjoiM2RiZjgyYjAtYjZhZi00MDg2LTgwMjEtOGFjM2E5MjRmZDQ4In0.kbCQQatd9LWU6yr9l4FSynIhK49WRXpYrlRuqam6xZqF-uj_JrWAD1BpWmo0kEPr3hyV8vZnRKqh7qWHwnOrDg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

