FROM node:18-alpine

WORKDIR /app

# Install dependencies first (for docker layer caching)
COPY package.json /app/
RUN npm install

# Copy project files
COPY . /app/

# Expose port
EXPOSE 3000

# Start command
CMD ["npm", "run", "dev"]
