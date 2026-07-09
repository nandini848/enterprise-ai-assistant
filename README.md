\## 🚀 Deployment



This project is deployed on AWS EC2 using Docker.



🌐 Live URL: http://13.60.63.87:8000



📄 API Documentation: http://13.60.63.87:8000/docs

\# Enterprise AI Assistant



An AI-powered PDF Question Answering Assistant built using FastAPI, LangChain, Ollama, and ChromaDB.



\## Features



\* User Registration and Login using JWT Authentication

\* Upload and store multiple PDF documents

\* Ask questions from uploaded PDFs

\* Retrieval-Augmented Generation (RAG)

\* Chat history management

\* Source document tracking

\* Dockerized application

\* Simple frontend using HTML, CSS, and JavaScript



\## Tech Stack



\* Python

\* FastAPI

\* LangChain

\* Ollama (Llama 3.2)

\* ChromaDB

\* SQLite

\* Docker

\* HTML, CSS, JavaScript



\## Project Structure



```text

enterprise-ai-assistant/

│── app.py

│── database.py

│── models.py

│── requirements.txt

│── Dockerfile

│── docker-compose.yml

│── frontend/

│── uploads/

│── chroma\_db/

```



\## Installation



```bash

git clone https://github.com/nandini848/enterprise-ai-assistant.git

cd enterprise-ai-assistant

pip install -r requirements.txt

uvicorn app:app --reload

```



\## Docker



```bash

docker build -t enterprise-ai .

docker run -p 8000:8000 enterprise-ai

```



\## API Endpoints



\* POST /register

\* POST /login

\* POST /upload

\* POST /ask

\* GET /history

\* DELETE /history



\## Future Enhancements



\* AWS Deployment

\* React Frontend

\* User-specific PDF storage

\* Admin Dashboard

\* Better UI and Analytics



\## Author



\*\*Nandini M N\*\*



GitHub: https://github.com/nandini848

LinkedIn: Add your LinkedIn profile link here.



\## Screenshots



\### Register Page

!\[Register](screenshots/register.png)



\### Login Page

!\[Login](screenshots/login.png)



\### Upload Page

!\[Upload](screenshots/upload.png)



\### Chat Page

!\[Chat](screenshots/chat.png)



\### Swagger UI

!\[Swagger](screenshots/swagger.png)



