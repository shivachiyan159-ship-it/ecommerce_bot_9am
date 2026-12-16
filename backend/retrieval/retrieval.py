import os
import sys

from dotenv import load_dotenv

from backend.exception.custom_exception import CustomException
from backend.utils.config_loader import load_config
from backend.utils.model_loader import ModelLoader
from backend.logger import GLOBAL_LOGGER as log
from langchain_qdrant import QdrantVectorStore


class ConversationalRAG:
    # attributes
    # methods
    # constructor

    def __init__(self):
        # build retrival
        load_dotenv()
        self.model_loader = ModelLoader()
        self.embedmodel = self.model_loader.load_embedding()
        self.config = load_config()
        self.llm = self.__load_llm()
        self.retrievar = self.__load_qdrnt_retrievar()

        # build prompt
        log.info("building lcel chain")
        self.chain = None
        if self.retrievar is not None:
            pass

    def __load_qdrnt_retrievar(self):
        try:
            vectorstore = QdrantVectorStore.from_existing_collection(
                embedding=self.embedmodel,
                url=os.getenv("QDRANT_URL"),
                api_key=os.getenv("QDRANT_API_KEY"),
                collection_name="ecommerce_bot_9am",
                timeout=120
            )

            top_k = self.config["retriver"]["top_k"]
            retrievar = vectorstore.as_retriever(search_args={"k": top_k})
            log.info("Succcessfully craeted retrievar")
            return retrievar

        except Exception as e:
            pass

    def __load_llm(self):
        try:
            llm = self.model_loader.load_llm()
            if not llm:
                raise ValueError("LLM could not be found")

            log.info("LLM Loaded successfully")
            return llm

        except Exception as e:
            log.error(f"failed to load llm {str(e)}")
            raise CustomException(f"failed to load llm {str(e)}", sys)

    def ChatQuery(self, query, chat_history):
        pass
