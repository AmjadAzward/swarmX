FROM node:24-bookworm-slim
WORKDIR /srv
COPY package*.json ./
RUN npm ci
COPY app app
COPY tsconfig.json postcss.config.mjs ./
ARG NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
RUN npm run build && chown -R node .next
USER node
CMD ["node_modules/.bin/next","start","-H","0.0.0.0"]
