FROM node:20-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm ci --no-audit --no-fund

COPY . .

ENV NODE_OPTIONS=--max-old-space-size=1400

RUN npm run build -- --ssr=false --prerender=false

FROM nginx:stable-alpine

COPY --from=build /app/dist/hidrosul/browser/ /usr/share/nginx/html/
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
