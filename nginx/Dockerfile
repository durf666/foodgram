# Сборка фронтенда
FROM node:18 AS build_frontend
WORKDIR /app
COPY frontend/package*.json ./
RUN npm install --legacy-peer-deps
COPY frontend ./
RUN npm run build

# Финальный образ nginx
FROM nginx:1.25.4-alpine
COPY nginx/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build_frontend /app/build/ /usr/share/nginx/html/