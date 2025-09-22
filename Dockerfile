FROM python:3.9-slim

# --- Mise à jour + dépendances système nécessaires à dlib/opencv ---
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    libopenblas-dev \
    liblapack-dev \
    libx11-dev \
    libgtk2.0-dev \
    libboost-all-dev \
    && rm -rf /var/lib/apt/lists/*

# --- Création dossier de l’app ---
WORKDIR /app

# --- Copie des fichiers de dépendances ---
COPY requirements.txt .

# --- Installation des packages Python ---
RUN pip install --no-cache-dir -r requirements.txt

# --- Copie du code ---
COPY . .

# --- Port d'écoute FastAPI ---
EXPOSE 8000

# --- Lancement du serveur ---
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
