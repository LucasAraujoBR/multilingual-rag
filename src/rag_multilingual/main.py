from __future__ import annotations

import uvicorn


def run() -> None:
    uvicorn.run(
        "rag_multilingual.interfaces.api.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )


if __name__ == "__main__":
    run()
