from langchain_text_splitters import (
    CharacterTextSplitter,
    RecursiveCharacterTextSplitter
)

text = '''
Text splitters divide long documents into smaller chunks. This helps language models process information within their context limits.


Keeping related sentences together improves search accuracy. A small overlap ensures context is not lost between adjacent segments.


Once split, each chunk is converted into a vector embedding. These vectors are then stored in a database for fast retrieval.
'''


# fixed size splitting

fixed = CharacterTextSplitter(
    separator="",
    chunk_size=100,
    chunk_overlap=0
)

chunks = fixed.split_text(text)
print("\n Fixed Size Chunking \n")
for i,chunk in enumerate(chunks):
    print(f"Chunk {i+1}: {chunk}\n")


# Paragraph Splitting

paragraph = CharacterTextSplitter(
    separator="\n\n",
    chunk_size=100,
    chunk_overlap=0
)

paragraph_chunk = paragraph.split_text(text)

print("\n Paragraph Chunking \n")
for i, chunk in enumerate(paragraph_chunk):
    print(f"Chunk {i+1}: {chunk}\n")


# recursive Chunking

recursive = RecursiveCharacterTextSplitter(
    chunk_size=100,
    chunk_overlap=0
)

recursive_chunk = recursive.split_text(text)

print("\n Recursive Chunking \n")
for i, chunk in enumerate(recursive_chunk):
    print(f"Chunk {i+1}: {chunk}\n")