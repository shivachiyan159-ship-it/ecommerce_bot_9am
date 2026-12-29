import os
import sys

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_qdrant import QdrantVectorStore
from backend.exception.custom_exception import CustomException
from backend.prompts.prompts_library import context_qa_prompt
from backend.utils.config_loader import load_config
from backend.utils.model_loader import ModelLoader
from datasets import Dataset
from ragas import evaluate
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from langchain_community.embeddings import HuggingFaceBgeEmbeddings

from ragas.metrics import (
    AnswerCorrectness,
    AnswerRelevancy,
    ContextPrecision,
    ContextRecall,
    Faithfulness
)

questions = [
    # Returns and Refunds Policy
    "What is the return window for eligible products and how can customers submit a return request?",

    "Can a customer return a personal-care product after opening its seal?",

    "How long does it take to initiate a refund after a returned product passes inspection, and what are the available refund methods?",

    # Shipping and Delivery Policy
    "How long does Northstar Commerce take to process and deliver an in-stock order?",

    "Can a customer change the delivery address after the order has been dispatched?",

    "What should the support team do if shipment tracking has not been updated for five consecutive calendar days?",

    # Payments, Cancellations and Coupons Policy
    "What should a customer do if money is debited from their bank account but the order status remains pending?",

    "Can a customer cancel an order after it has been handed over to the delivery partner?",

    "Can customers apply multiple coupons to a single order or apply a coupon after placing an order?",

    # Product Warranty and Support Policy
    "When does the product warranty begin, and what happens to the warranty when a product is replaced?",

    "What types of damages and issues are generally excluded from standard product warranty coverage?",

    "What should a customer do if a product overheats, emits smoke, or produces sparks?",

    # Privacy and Account Security Policy
    "Is an order number alone sufficient to verify a customer's identity before disclosing order details?",

    "Can customer support staff ask customers to share their passwords, UPI PINs, or OTPs through chat or email?",

    "How can customers request the deletion of their personal information, and can transaction records be deleted immediately?"
]

ground_truths = [
    # Returns and Refunds Policy
    "Customers may request a return for eligible products within 10 calendar days from the delivery date. The return request must be submitted through Account > Orders > Return Item. The delivery date recorded in the order system is used to calculate the return window. Product-specific conditions may apply.",

    "Personal-care products are generally non-returnable after their seal has been opened, unless they arrive damaged, defective, or incorrect. Visible delivery damage or an incorrect item should be reported within 48 hours of delivery.",

    "After the returned item passes inspection, an approved refund is normally initiated within 5 to 7 business days. Prepaid orders are refunded to the original payment method where supported. Cash-on-delivery orders may be refunded to a verified bank account or store credit, subject to customer selection and verification. Banks and payment providers may take additional time to post the credit.",

    # Shipping and Delivery Policy
    "In-stock orders are normally processed within 1 to 2 business days after payment confirmation. Standard delivery usually takes 3 to 7 business days after dispatch. Processing time is separate from transit time. Delivery estimates may be affected by remote locations, weather, operational disruptions, and public holidays.",

    "Customers may request a delivery address correction before the order is handed over to the delivery partner. After dispatch, an address change cannot be guaranteed. Customer Support must obtain carrier confirmation before promising an address change.",

    "If shipment tracking has not been updated for 5 consecutive calendar days, Customer Support should open a carrier trace and provide an update within 3 business days. A parcel is not considered confirmed lost solely because its estimated delivery date has passed.",

    # Payments, Cancellations and Coupons Policy
    "If money is debited but the order remains pending, the customer should wait up to 30 minutes for the order status to update before retrying. If the order remains pending, Customer Support should verify the payment reference and payment gateway status. Customers should avoid placing repeated orders while the original payment is being investigated.",

    "Normal order cancellation is unavailable after the order has been handed over to the delivery partner. Customers may use the applicable return process after delivery. Cancellation can generally be requested before the order is packed for dispatch, although some made-to-order or digital products may become non-cancellable earlier.",

    "Unless stated otherwise, only one coupon may be applied per order. Coupons must be valid at checkout and may have minimum-cart, product, category, customer, or expiry restrictions. Coupons cannot normally be applied retroactively after an order has been placed.",

    # Product Warranty and Support Policy
    "Unless the product listing states otherwise, the warranty begins on the date the product is delivered to the customer. A replacement product may carry the remaining warranty period of the original product unless the manufacturer provides a new warranty in writing.",

    "Standard warranty coverage generally excludes accidental damage, liquid damage, misuse, unauthorized repair, normal wear and tear, cosmetic damage that does not affect functionality, and consumable parts, unless the product-specific warranty states otherwise.",

    "If a product overheats, emits smoke, produces sparks, or presents another immediate safety concern, the customer should stop using the product, disconnect its power supply if it is safe to do so, and contact Customer Support. Customer Support should escalate the case to the Product Safety Team.",

    # Privacy and Account Security Policy
    "No. An order number alone is not sufficient to verify a customer's identity. Customer Support must verify the customer using the approved verification process before disclosing order details, changing account information, or discussing a refund destination.",

    "No. Customer Support staff must never ask customers for passwords, UPI PINs, card PINs, or banking passwords. Staff must not request OTPs through chat or email. Customers should enter verification codes only through the official Northstar Commerce application or website verification flow.",

    "Customers may submit a privacy request through Account > Privacy Request or contact the Privacy Team. Requests are reviewed based on identity verification, legal retention requirements, and operational needs. Customer Support must not promise immediate deletion of transaction records that are legally required to be retained."
]


def format_docs(docs):
    context = " ".join([doc.page_content for doc in docs])
    return context


def generate_answer(question: str, context: str) -> str:
    """generate an answer based on context."""
    GROQ_MODEL = "openai/gpt-oss-20b"
    llm = ChatGroq(
        model=GROQ_MODEL,
        temperature=0.2,
        max_tokens=None
    )
    prompt = context_qa_prompt.invoke({"input": question, "context": context})

    response = llm.invoke(prompt)
    return response.content


def load_qdrnt_retrievar():

    try:
        config = load_config()
        embed_model = ModelLoader().load_embedding()
        vectorstore = QdrantVectorStore.from_existing_collection(
            embedding=embed_model,
            url=os.getenv("QDRANT_URL"),
            api_key=os.getenv("QDRANT_API_KEY"),
            collection_name="ecommerce_bot_9am",
            timeout=120
        )

        top_k = config["retriver"]["top_k"]
        retrievar = vectorstore.as_retriever(search_kwargs={"k": top_k})
        return retrievar

    except Exception as e:
        raise CustomException(f"failed to get retriever {str(e)}", sys)


def prepare_ragasdata(questions, ground_truths, retrivar):
    rows = []
    for question, groundtruth in zip(questions, ground_truths):
        print(f"processing: {question}")

        # retirve relevant chunks
        retrived_chunks = retrivar.invoke(question)
        ragas_contexts = [doc.page_content for doc in retrived_chunks]
        context = format_docs(retrived_chunks)

        # generate answer
        answer = generate_answer(question, context)

        rows.append({
            "user_input": question,
            "retrieved_contexts": ragas_contexts,
            "response": answer,
            "reference": groundtruth
        })

    evaluation_dataset = Dataset.from_list(rows)
    return evaluation_dataset


def run_ragas_evaluation(questions, ground_truths, retrivar):
    eval_dataset = prepare_ragasdata(
        questions, ground_truths, retrivar
    )

    ragas_llm = LangchainLLMWrapper(
        ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0,
            api_key=os.getenv("GROQ_API_KEY")
        )
    )

    ragas_emb = LangchainEmbeddingsWrapper(
        HuggingFaceBgeEmbeddings(model_name="BAAI/bge-small-en-v1.5")
    )

    scores = evaluate(
        eval_dataset,
        metrics=[
            AnswerCorrectness(),
            AnswerRelevancy(),
            Faithfulness(),
            ContextPrecision(),
            ContextRecall()
        ],
        llm=ragas_llm,  # this acts like a judge
        embeddings=ragas_emb
    )
    return scores


if __name__ == "__main__":
    load_dotenv()
    retrievar = load_qdrnt_retrievar()
    result = run_ragas_evaluation(questions, ground_truths, retrievar)
    print("RAGAS Evaluation Results")
    print("="*50)
    print(result)
