"""
Handles the connection to our MongoDB database.
Centralizing this in one file means every other file (views, CRUD
functions) can import 'db' from here instead of reconnecting each time.
"""

from pymongo import MongoClient


MONGO_CONNECTION_STRING = "mongodb+srv://rupalipawar5151_db_user:RKPMkLAch8hNlmWj@cluster0.t8zoisy.mongodb.net/?appName=Cluster0"

client = MongoClient(MONGO_CONNECTION_STRING)

# 'ruralconnect_db' is the database name — MongoDB creates it
# automatically the first time we save data into it.
db = client['ruralconnect_db']

# 'grievances_collection' is like a "table" in SQL terms.
grievances_collection = db['grievances']