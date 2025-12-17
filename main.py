from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from hashlib import sha256
from database import conectar, criar_tabela

app = FastAPI(title="API Login Global")

criar_tabela()

class User(BaseModel):
    usuario: str
    senha: str

def hash_senha(senha: str) -> str:
    return sha256(senha.encode()).hexdigest()

@app.post("/register")
def register(user: User):
    conn = conectar()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO usuarios (usuario, senha) VALUES (?, ?)",
            (user.usuario, hash_senha(user.senha))
        )
        conn.commit()
        return {"success": True, "message": "Usuário cadastrado"}
    except:
        raise HTTPException(status_code=400, detail="Usuário já existe")
    finally:
        conn.close()

@app.post("/login")
def login(user: User):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM usuarios WHERE usuario=? AND senha=?",
        (user.usuario, hash_senha(user.senha))
    )

    resultado = cursor.fetchone()
    conn.close()

    if resultado:
        return {"success": True}
    else:
        raise HTTPException(status_code=401, detail="Login inválido")
