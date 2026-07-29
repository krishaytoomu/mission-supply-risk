FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt pyproject.toml ./
COPY src ./src
COPY web ./web
COPY scripts ./scripts
RUN pip install --no-cache-dir -r requirements.txt && pip install --no-deps -e .

EXPOSE 8080
CMD ["sh", "-c", "python scripts/train.py && python -m mission_supply.api"]
