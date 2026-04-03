FROM node:20-alpine

WORKDIR /app

COPY package.json package-lock.json* ./

RUN npm install

COPY . .

# Build the app to serve via preview or another server
RUN npm run build

# Vite preview default port is 4173, but we configured vite to use 3000
EXPOSE 3000

CMD ["npm", "run", "dev", "--", "--host"]
