from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.concurrency import asynccontextmanager
from fastapi.params import File, Form
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from backend.logger import GLOBAL_LOGGER as log
from backend.ingestion.document_ingestion import DocumentIngestion
from dotenv import load_dotenv
import os

from backend.retrieval.retrieval import ConversationalRAG
from backend.utils.chat_history import get_chat_history, init_chat_db, save_chat_turn
from backend.utils.file_ops import FastAPIFileAdapter
from langsmith import traceable

load_dotenv()
FileUploadPath = os.getenv("File_Upload_Path")

# C:\Users\Admin\OneDrive\Desktop\ecommerce_bot_9am
BASE_DIR = Path(__file__).resolve().parents[2]

# C:\Users\Admin\OneDrive\Desktop\ecommerce_bot_9am\frontend
UI_DIR = BASE_DIR/"frontend"

# add lifespan logic


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_chat_db()
    yield


app = FastAPI(lifespan=lifespan)

app.mount(
    "/static",
    StaticFiles(directory=UI_DIR/"static"),
    name="static"
)


@app.get("/")
def greet():
    return FileResponse(UI_DIR/"index.html")


@app.post("/chat/ingestion")
def document_ingestion(files: List[UploadFile] = File(...),
                       chunk_size=Form(1000),
                       chunk_overlap=Form(200)):
    try:
        log.info("document ingestion started")
        wrappedobj = [FastAPIFileAdapter(file) for file in files]
        docingestion = DocumentIngestion()
        docingestion.insertvectordb(
            wrappedobj, FileUploadPath, int(chunk_size), int(chunk_overlap))
        log.info("Document Ingestion completed successfully")
        return {"Response": "Docuemnt ingestion completed successfully", "session_id": docingestion.session_id}

    except Exception as e:
        log.error(f"Docuemnt ingestion failed {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"indexing failed {str(e)}")


@app.post("/chat/query")
@traceable(name="POST /ecommercechat/query", run_type="chain")
def ChatQuery(question=Form(...), session_id: Optional[str] = Form(None)):
    try:
        log.info(f"calling chatquery method : {session_id}")
        cr = ConversationalRAG()
        # logic to get the chathistory from db
        chat_history = get_chat_history(session_id, 30)
        answer = cr.ChatQuery(question, chat_history)
        # logic to insert the chathistory into db
        save_chat_turn(session_id, question, answer)

        log.info(
            "completed chatquery method calling and got the response successfully")
        return {"answer": answer}

    except Exception as e:
        log.error(f"Chat Query failed: {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"Chat Query failed: {str(e)}")
