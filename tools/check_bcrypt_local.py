import bcrypt

h = b"$2b$12$Z3XMbrEQaZBUzYIDy5mY4uJtUhmf3fnnrW39UTK51jz09IekDV8DC"
print(bcrypt.checkpw(b"admin123", h))
