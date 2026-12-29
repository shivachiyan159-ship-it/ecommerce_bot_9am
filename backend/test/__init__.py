# generally
# ragas  - evaluation frmawork
# langsmith - observability tool (how many tokens , cost , retiriveal )
# evals

# we have to prepare golden data set
# prescission ,recall , faithfulness and answer relevancy


# evaluation has two phases
# retrivel evalaution (precission ,recall)
# generation evaluation (faithfulness and answer relevancy , answer corretness)

# 0 to 1
# 0.90

# build prompt
# (question + retrived context)

# llm should answer from this context
# faithfulness(control hallucination) - # llm generating answer from this context ( 0 to 1) - 0.80

# precission - how many cotrect chunks releted to our question
# chunks (5)  - 100
# top - 5  -  3/5 = 0.60
# recall - how many correct chunks retrievd

# vector db has 100 chunks
# 4 chunks is tehre in vector db
# 5 chunks (4 correct )  - 3/4=100

# narayana college
# hired generative engineer
# build teh bot (mathcs , physics , chemistry)

# llm (mathcs , physics , chemistry)

# answer correctness (comparing ground truth with llm answer ,
# so we can measure how close the chatbot answer)

# answer relevancy - (is it chatbot answer addressing user question or not )

# question
# answer

# generated answer ()
