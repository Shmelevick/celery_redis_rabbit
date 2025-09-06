from pymongo import MongoClient


client = MongoClient("localhost", port=27017)

products_db = client["products_db"]

products = products_db["products"]

products.delete_many({})


products.insert_many(
    [
        {"name": "Moloko+", "price": 93},
        {"name": "Kefir", "price": 50},
    ]
)

data = products.find({"price": {"$gt": 80}})

print(f"{data=}")


for document in data:
    print(f"{document=}")
