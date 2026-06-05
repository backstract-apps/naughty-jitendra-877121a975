

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-cab20eee3feb471998ed13a29fd28c84-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA2MjcwMDQsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU5NWEzLWQzMDEtNzc0Zi04ZmQ3LTU5YWY5YzA0ZDdmMyJdfSwicnciOnsibnMiOlsiMDE5ZTk1YTMtZDMwMS03NzRmLThmZDctNTlhZjljMDRkN2YzIl19fSwicmlkIjoiODBlZWFiNDQtNWE4Mi00M2E3LWE3MjYtNDA0NzMzNmY5YjdiIn0.srSI7BJ_JbPH_USgPMqWN0097wlPX-jDVeP7cJkKUhKyboSeIJXEY1irPWaw299fwPgnV1Ojdp-AY7gNsVVpAA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

