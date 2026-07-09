from dotenv import load_dotenv
load_dotenv()

from langchain_ollama import OllamaLLM
from fastapi import FastAPI, UploadFile, File, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from database import engine, SessionLocal, Base
from models import User, ChatHistory
from passlib.context import CryptContext
from jose import jwt, JWTError
import os

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_FOLDER = "uploads"
CHROMA_FOLDER = "chroma_db"

SECRET_KEY = "mysecretkey"
ALGORITHM = "HS256"

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

Base.metadata.create_all(bind=engine)

# Create folders if not present
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CHROMA_FOLDER, exist_ok=True)


# ---------------- JWT VERIFY ----------------

def get_current_user(token: str):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")

        if username is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

        return username

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )


# ---------------- HOME ----------------

@app.get("/")
def home():
    return {
        "message": "Hello Nandini! My AI project is working."
    }


# ---------------- REGISTER ----------------

@app.post("/register")
def register(username: str, password: str):

    db = SessionLocal()

    existing = db.query(User).filter(
        User.username == username
    ).first()

    if existing:
        return {
            "message": "User already exists"
        }

    hashed_password = pwd_context.hash(password)

    user = User(
        username=username,
        password=hashed_password
    )

    db.add(user)
    db.commit()

    return {
        "message": "User registered successfully"
    }


# ---------------- LOGIN ----------------

@app.post("/login")
def login(username: str, password: str):

    db = SessionLocal()

    user = db.query(User).filter(
        User.username == username
    ).first()

    if not user:
        return {
            "message": "Invalid username"
        }

    if not pwd_context.verify(
        password,
        user.password
    ):
        return {
            "message": "Invalid password"
        }

    token = jwt.encode(
        {"sub": username},
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return {
        "access_token": token
    }


# ---------------- MULTIPLE PDF UPLOAD ----------------

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    file_path = os.path.join(
        UPLOAD_FOLDER,
        file.filename
    )

    with open(file_path, "wb") as f:
        f.write(await file.read())

    loader = PyPDFLoader(file_path)
    docs = loader.load()

    # Store filename metadata
    for doc in docs:
        doc.metadata["source"] = file.filename

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    chunks = splitter.split_documents(docs)

    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    vector_db = Chroma(
        persist_directory=CHROMA_FOLDER,
        embedding_function=embeddings
    )

    vector_db.add_documents(chunks)

    return {
        "message": "PDF uploaded successfully",
        "filename": file.filename,
        "number_of_chunks": len(chunks)
    }


# ---------------- ASK QUESTION ----------------

@app.post("/ask")
async def ask_question(
    question: str,
    token: str = Header(...)
):

    username = get_current_user(token)

    db_session = SessionLocal()

    user = db_session.query(User).filter(
        User.username == username
    ).first()

    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    vector_db = Chroma(
        persist_directory=CHROMA_FOLDER,
        embedding_function=embeddings
    )

    docs = vector_db.similarity_search(
        question,
        k=3
    )

    context = ""

    for doc in docs:
        context += doc.page_content + "\n\n"

    source = "Unknown"

    if len(docs) > 0:
        source = docs[0].metadata.get(
            "source",
            "Unknown"
        )

    previous_chats = db_session.query(
        ChatHistory
    ).filter(
        ChatHistory.user_id == user.id
    ).order_by(
        ChatHistory.id.desc()
    ).limit(5).all()

    chat_history = ""

    for chat in reversed(previous_chats):
        chat_history += (
            "User: "
            + chat.question
            + "\nAssistant: "
            + chat.answer
            + "\n\n"
        )

    llm = OllamaLLM(
        model="llama3.2"
    )

    prompt = f"""
You are an Enterprise AI Knowledge Assistant.

Previous Conversation:
{chat_history}

Document Context:
{context}

Current User Question:
{question}

Rules:
1. Answer only using the document context.
2. Use previous conversation only for follow-up questions.
3. If the answer is not present in the document, say:
"I could not find this information in the uploaded document."

Answer:
"""

    answer = llm.invoke(prompt)

    chat = ChatHistory(
        user_id=user.id,
        question=question,
        answer=answer
    )

    db_session.add(chat)
    db_session.commit()

    return {
        "user": username,
        "question": question,
        "answer": answer,
        "source": source,
        "message": "Chat saved successfully"
    }


# ---------------- GET CHAT HISTORY ----------------

@app.get("/history")
def get_history(
    token: str = Header(...)
):

    username = get_current_user(token)

    db_session = SessionLocal()

    user = db_session.query(User).filter(
        User.username == username
    ).first()

    chats = db_session.query(
        ChatHistory
    ).filter(
        ChatHistory.user_id == user.id
    ).all()

    history = []

    for chat in chats:
        history.append(
            {
                "question": chat.question,
                "answer": chat.answer
            }
        )

    return {
        "user": username,
        "history": history
    }


# ---------------- DELETE CHAT HISTORY ----------------

@app.delete("/history")
def delete_history(
    token: str = Header(...)
):

    username = get_current_user(token)

    db_session = SessionLocal()

    user = db_session.query(User).filter(
        User.username == username
    ).first()

    db_session.query(
        ChatHistory
    ).filter(
        ChatHistory.user_id == user.id
    ).delete()

    db_session.commit()

    return {
        "message": "Chat history deleted successfully"
    }