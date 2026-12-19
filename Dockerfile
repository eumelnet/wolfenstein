FROM python:3.12-alpine AS build
WORKDIR /app
COPY build.py start.py web.js web.css ./
RUN python build.py

FROM nginxinc/nginx-unprivileged:stable-alpine
COPY --from=build /app/dist/ /usr/share/nginx/html/
EXPOSE 8080
