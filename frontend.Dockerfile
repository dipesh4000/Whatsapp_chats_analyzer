FROM node:20-alpine

WORKDIR /app/frontend

COPY frontend/package*.json ./

RUN npm ci

COPY frontend .

EXPOSE 3000

ENV NEXT_PUBLIC_API_URL=http://localhost:8000

CMD ["npm", "run", "dev"]
