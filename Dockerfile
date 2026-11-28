FROM node:22-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install --omit=dev
COPY src ./src
COPY public ./public
EXPOSE 3001 3002 3003
CMD ["node", "src/service-a.js"]
