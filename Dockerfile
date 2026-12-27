FROM python:3.15.1-slim-trixie

WORKDIR /bot

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY . .

ENTRYPOINT [ "python", "-u", "bot.py" ]
