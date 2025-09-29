# Latest Node.js LTS on Alpine
FROM node:lts-alpine

WORKDIR /app

# Copy the service code
COPY server.js .

# Install minimal runtime deps (no package.json needed)
RUN npm install --omit=dev express cors check-disk-space

ENV PORT=8080
#EXPOSE 8080

CMD ["node", "server.js"]
