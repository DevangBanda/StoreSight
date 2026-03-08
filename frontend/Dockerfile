FROM node:20-alpine AS build
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install
COPY . .
ARG VITE_API_BASE=/api
ARG VITE_SOCKET_BASE=/
ENV VITE_API_BASE=$VITE_API_BASE
ENV VITE_SOCKET_BASE=$VITE_SOCKET_BASE
RUN npm run build

FROM nginx:1.27-alpine
COPY --from=build /app/dist /usr/share/nginx/html
