import sys

from backend.exception.custom_exception import CustomException
from backend.utils.file_ops import generate_session_id, read_documents, save_uplaod_files
from backend.utils.model_loader import ModelLoader
from backend.logger import GLOBAL_LOGGER as log
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_qdrant import QdrantVectorStore
from dotenv import load_dotenv
import os


class DocumentIngestion:
    # attributes
    # methods
    # constrcutor

    def __init__(self):
        self.model_loader = ModelLoader()
        load_dotenv()
        self.session_id = generate_session_id()
        log.info(
            f"model loader object created successfully and session id : {self.session_id}")

    def __splitchunks(self, docs, chunksize=1000, chunkoverloap=200):
        try:
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=chunksize,
                chunk_overlap=chunkoverloap,
                separators=["\n\n", "\n", " "]
            )
            chunks = splitter.split_documents(docs)

            log.info("Docunent split completed")
            return chunks

        except Exception as e:
            log.error(f"failed chunking {str(e)}")
            raise CustomException(f"failed chunking {str(e)}", sys)

    def __storevectordb(self, chunks):
        try:
            embed_model = self.model_loader.load_embedding()
            QdrantVectorStore.from_documents(
                documents=chunks,
                embedding=embed_model,
                url=os.getenv("QDRANT_URL"),
                api_key=os.getenv("QDRANT_API_KEY"),
                collection_name="ecommerce_bot_9am",
                batch_size=30,
                timeout=120,
                force_recreate=True
            )

            log.info("saved vectors into vectordb")

        except Exception as e:
            log.error(f"failed storing vector db: {str(e)}")
            raise CustomException(f"failed storing vector db: {str(e)}", sys)

    def insertvectordb(self, uploadfiles, targetpath, chunksize, chunkoverlap):
        try:
            # save files
            paths = save_uplaod_files(uploadfiles, targetpath)
            # read  documnts
            docs = read_documents(paths)
            # split chinks
            chunks = self.__splitchunks(docs, chunksize, chunkoverlap)
            # convert chunks into embeddings and store into vectordb
            self.__storevectordb(chunks)

        except Exception as e:
            log.error(f"failed insertvectordb method: {str(e)}")
            raise CustomException(
                f"failed insertvectordb method: {str(e)}", sys)
