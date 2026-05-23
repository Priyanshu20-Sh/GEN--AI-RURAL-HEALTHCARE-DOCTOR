from langchain_text_splitters import RecursiveCharacterTextSplitter
def text_split(docs):
    text = RecursiveCharacterTextSplitter(chunk_size = 900,chunk_overlap = 150)
    text_splits=text.split_documents(docs)
    return text_splits