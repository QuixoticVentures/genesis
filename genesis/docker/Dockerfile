# Use an official base image
FROM node:14-alpine as builder

# Set working directory
WORKDIR /app

# Copy package.json and package-lock.json
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy the source code
COPY . .

# Build the application
RUN npm run build

# --- Multi-stage build ---

# Use an official base image for the runtime
FROM node:14-alpine

# Set working directory
WORKDIR /app

# Copy runtime dependencies from the builder stage
COPY --from=builder /app/package*.json ./
RUN npm ci --only=production

# Copy the build output from the builder stage
COPY --from=builder /app/dist ./dist

# Expose the required port
EXPOSE 3000

# Set metadata
LABEL maintainer="Your Name <youremail@example.com>"
LABEL version="1.0"
LABEL description="Sample Node.js application"

# Run the application
CMD ["npm", "start"]
