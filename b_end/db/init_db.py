"""
from . import models, database

def init():
    print("Creating tables...")
    models.Base.metadata.create_all(bind=database.engine)
    print("Done.")

if __name__ == "__main__":
    init()
"""

from .session import engine
from .base import Base
from .models import CampaignPageMap

def init():
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)
    print("Done.")
    
if __name__ == "__main__":
    init()