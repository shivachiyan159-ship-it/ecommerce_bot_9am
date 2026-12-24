from langchain_core.runnables import RunnableLambda
from operator import itemgetter
import os
import sys

from dotenv import load_dotenv

from backend.exception.custom_exception import CustomException
from backend.utils.config_loader import load_config
from backend.utils.model_loader import ModelLoader
from backend.logger import GLOBAL_LOGGER as log
from langchain_qdrant import QdrantVectorStore
from backend.prompts.prompts_library import PROMPT_REGISTRY
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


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

        # build chain
        log.info("building lcel chain")
        self.chain = None
        if self.retrievar is not None:
            self.__lcel_chain()
            log.info("completed lcel chain building")

    def __format_docs(self, docs):
        log.info(f"Retrieved {len(docs)} chunks")
        for i, doc in enumerate(docs, start=1):
            source = doc.metadata.get("source", "unknown")
            page = doc.metadata.get("page", "N/A")
            log.info(
                f"Chunk {i} | source={source} | page={page} | content={doc.page_content}"
            )
        context = "\n\n".join([doc.page_content for doc in docs])
        return context

    def __lcel_chain(self):
        try:
            # rewrite user question with chathistory context

            context_question_prompt: ChatPromptTemplate = PROMPT_REGISTRY["contextualize_question"]

            question_rewriter_chain = (
                {"input": itemgetter(
                    "input"), "chat_history": itemgetter("chat_history")}
                | context_question_prompt
                | self.llm
                | StrOutputParser()
                | RunnableLambda(self.__log_rewritten_query)
            )

            # reqwritequestion = question_rewriter_chain.invoke(
            #     {"input": "what is the return policy", "chat_history": []})
            # lisiofchunks = self.retrievar.invoke(reqwritequestion)
            # retrieveedcontext = self.__format_docs(lisiofchunks)

            retrieved_context = question_rewriter_chain | self.retrievar | self.__format_docs

            # log.info(f"retriebved chaunks: {retrieveedcontext}")

            # 2. Answer using retrieved context + question rewrite

            context_qa_prompt: ChatPromptTemplate = PROMPT_REGISTRY["context_qa"]

            self.chain = (
                {"input": itemgetter("input"), "context": retrieved_context}
                | context_qa_prompt
                | self.llm
                | StrOutputParser()
            )

            log.info("LCEL graph or chain build successfully")

        except Exception as e:
            log.error(
                f"failed to build LCEL chain in ConverstationalRAG {str(e)}")
            raise CustomException(
                f"failed to build LCEL chain in ConverstationalRAG {str(e)}", sys)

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
            retrievar = vectorstore.as_retriever(search_kwargs={"k": top_k})
            log.info("Succcessfully craeted retrievar")
            return retrievar

        except Exception as e:
            log.error(f"failed to get retriever {str(e)}")
            raise CustomException(f"failed to get retriever {str(e)}", sys)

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
        try:
            if self.chain is None:
                raise ValueError("RAG chain not initialized")

            chat_history = chat_history or []
            payload = {"input": query, "chat_history": chat_history}

            answer = self.chain.invoke(payload)

            if not answer:
                log.warning(f"No answer generated {query}")
                return "No answer generated"

            log.info(
                f"chain invoked successfully and generated answer {query} {str(answer[:100])}")
            return answer

        except Exception as e:
            log.error(f"failed to invoke ConverstaionalRAG {str(e)}")
            raise CustomException(
                f"failed to invoke ConverstaionalRAG {str(e)}", sys)

    def __log_rewritten_query(self, query):
        log.info(f"Rewritten query sent to Qdrant: {query}")
        return query

# if __name__ == "__main__":
#     conrag=ConversationalRAG()
