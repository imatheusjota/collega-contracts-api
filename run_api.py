"""Ponto de entrada local para executar a API de contratos."""

import uvicorn

if __name__ == "__main__":
    uvicorn.run("src.api.app:app", host="127.0.0.1", port=8010, reload=True)
