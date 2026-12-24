import os
import sys

from dotenv import load_dotenv
from backend.logger import GLOBAL_LOGGER as log
from backend.utils.config_loader import load_config
from langchain_huggingface import HuggingFaceEmbeddings
from backend.exception.custom_exception import CustomException

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI


class ModelLoader:
    # attributes
    # methods
    # constructor
    def __init__(self):
        load_dotenv()  # for loading env variables in python environment
        log.info("loading llm")
        self.config = load_config()
        log.info(f"loading configs coimpleted {self.config}")

    def load_embedding(self):
        try:
            embed_model_name = self.config["embedding_model"]["huggingface"]["model_name"]
            log.info(
                f"loaded embedding model name from config {embed_model_name}")
            return HuggingFaceEmbeddings(model_name=embed_model_name)

        except Exception as e:
            log.error(f"Error loading embedding model {str(e)}")
            raise CustomException(
                f"Error loading embedding model {str(e)}", sys)

    def load_llm(self):
        try:
            llm_block = self.config["llm"]
            provider_key = os.getenv("LLM_PROVIDER")

            if provider_key not in llm_block:
                log.error(f"LLM provider not found in config {provider_key}")
                return ValueError(f"LLM provider {provider_key} not found in config")

            llm_config = llm_block[provider_key]

            model_name = llm_config.get("model_name", "")
            temperature = llm_config.get("temperature", "")
            max_output_tokens = llm_config.get("max_output_tokens", "")
            provider = llm_config.get("provider", "")

            log.info(
                f"loading llm {provider_key} and model name is {model_name}")

            if provider == "google":
                return ChatGoogleGenerativeAI(model=model_name, temperature=temperature, max_tokens=max_output_tokens)
            elif provider == "groq":
                return ChatGroq(model=model_name, max_tokens=max_output_tokens, temperature=temperature)
            else:
                return ChatOpenAI(model=model_name, max_tokens=max_output_tokens, temperature=temperature)

        except Exception as e:
            log.error(f"Error loading llm {str(e)}")
            raise CustomException(f"Error loading llm {str(e)}", sys)


loader = ModelLoader()
# test embedding model
# embedding = loader.load_embedding()
# embed_result = embedding.embed_query("hi how are you")
# print(embed_result)

# test llm
# try:
#     llm = loader.load_llm()
#     response = llm.invoke("what is ai")
#     print("="*70)
#     print(f"LLM Result is : {response.content}")
# except CustomException as e:
#     log.error(f"custom excepotion wjhile laoding llm {str(e)}")
