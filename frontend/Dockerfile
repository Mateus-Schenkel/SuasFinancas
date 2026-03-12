# Dockerfile-frontend

# Imagem base
FROM python:3.13

# Definir o diretório de trabalho no container
WORKDIR /app

# Copiar os arquivos de dependências e instalar
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir --upgrade -r /app/requirements.txt

# Copiar o restante dos arquivos do projeto
COPY . /app

# Comando para executar a aplicação
CMD ["streamlit", "run", "1_Dashboard.py", "--server.port=8501", "--server.address=0.0.0.0"]