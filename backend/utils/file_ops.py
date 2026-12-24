from pathlib import Path
import sys
from typing import Iterable, List
import uuid
from backend.logger import GLOBAL_LOGGER as log
from backend.exception.custom_exception import CustomException
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
import re
from datetime import datetime
from zoneinfo import ZoneInfo

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def save_uplaod_files(uploadfiles: Iterable, targetdir: str):
    try:
        # converting string to path
        targetdir = Path(targetdir)
        targetdir.mkdir(exist_ok=True)

        # [Path("C:\Users\Admin\OneDrive\Desktop\Ecommerce_bot_9am\data"),path("C:\Users\Admin\OneDrive\Desktop\Ecommerce_bot_9am\data")]
        saved: List[Path] = []

        for uf in uploadfiles:
            name = getattr(uf, "name", "file1.pdf")  # pythontutorial.pdf
            ext = Path(name).suffix.lower()  # .pdf or .txt

            if ext not in SUPPORTED_EXTENSIONS:
                log.warning(f"unsupported file {name}")
                continue
            # python tutorial  # python_tutorial
            safe_name = re.sub(r'[^a-zA-Z0-9_\-]', '_',
                               Path(name).stem).lower()

            # python_tutorial_7665tg.pdf
            file_name = f"{safe_name}_{uuid.uuid4().hex[:6]}{ext}"
            # 7665tghffgd35466777

            out = targetdir/file_name
            # "C:\Users\Admin\OneDrive\Desktop\Ecommerce_bot_9am\data\python_tutorial_7665tg.pdf"

            with open(out, "wb") as f:
                if hasattr(uf, "read"):
                    f.write(uf.read())
                else:
                    f.write(uf.getbuffer())

            saved.append(out)
        return saved

    except Exception as e:
        log.error(
            f"failed to save uplaod file {str(e)} and file path is {str(targetdir)}")
        raise CustomException(
            f"failed to save uplaod file {str(e)} and file path is {str(targetdir)}", sys)


class FastAPIFileAdapter:
    def __init__(self, uf):
        self.uf = uf
        self.name = uf.filename

    def getbuffer(self):
        self.uf.file.seek(0)
        return self.uf.file.read()


def read_documents(paths: Iterable[Path]):
    try:
        docs: List[any] = []
        for item in paths:
            ext = item.suffix.lower()
            if ext == ".pdf":
                loader = PyPDFLoader(item)   # loader
            elif ext == ".docx":
                # document(metadata, pagecontent)
                loader = Docx2txtLoader(item)
            elif ext == ".txt":
                # document(metadata, pagecontent)
                loader = TextLoader(item, encoding="utf-8")
            else:
                log.warning(f"unsupported extension {str(item)}")

            # [document(metadat,pagecontent),document(metadat,pagecontent) ......document(metadata,pageconytent)]
            alldocs = loader.load()

            docs.extend(alldocs)    # docs[document10,doccuemnt10,document5]

        log.info(f"docuemnt successfully loaded and count is : {len(docs)}")
        return docs

    except Exception as e:
        log.error("failed loading docuemnst", error=str(e))
        raise CustomException("Error loading documents")


def generate_session_id(prefix: str = "session"):
    ist = ZoneInfo("Asia/Kolkata")
    return f"{prefix}_{datetime.now(ist).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
