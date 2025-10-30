FROM node:18-alpine

WORKDIR /app

COPY package.json .
RUN npm install

COPY server.js .

EXPOSE 3000

# Use node directly instead of npm start
CMD ["node", "server.js"]