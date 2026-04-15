from fastapi import FastAPI
from pydantic import BaseModel
from typing import List

app = FastAPI()


class User(BaseModel):
    id: int
    name: str
    age: int

users: List[User] = []

# Root
@app.get("/")
def root():
    return {"message": "this is a test API"}

@app.get("/users")
def get_users():
    return users

# GET user by id
@app.get("/users/{user_id}")
def get_user(user_id: int):
    for user in users:
        if user.id == user_id:
            return user
    return {"message": "User not found"}

# POST create user
@app.post("/users")
def create_user(user: User):
    users.append(user)
    return user

# UPDATE user
@app.put("/users/{user_id}")
def update_user(user_id: int, updated_user: User):
    for index, user in enumerate(users):
        if user.id == user_id:
            users[index] = updated_user
            return updated_user
    return {"message": "User not found"}

# DELETE user
@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    for index, user in enumerate(users):
        if user.id == user_id:
            del users[index]
            return {"message": "User deleted"}
    return {"message": "User not found"}