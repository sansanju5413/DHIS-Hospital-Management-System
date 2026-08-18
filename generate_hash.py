from app import bcrypt

password = "billing123"

hashed_password = bcrypt.generate_password_hash(
    password
).decode("utf-8")

print(hashed_password)