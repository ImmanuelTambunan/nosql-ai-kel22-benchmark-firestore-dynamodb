FROM eclipse-temurin:21-jre-jammy

# Install Node.js 20 LTS and curl for healthchecks
RUN apt-get update && \
    apt-get install -y --no-install-recommends curl ca-certificates gnupg && \
    curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && \
    apt-get install -y --no-install-recommends nodejs && \
    npm install -g firebase-tools@13.29.1 && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY firebase.json .firebaserc firestore.indexes.json ./

# Pre-download Firestore Emulator binary at build time for fast, offline-safe startup
RUN firebase setup:emulators:firestore && mkdir -p /app/data

EXPOSE 8080 4000

CMD ["firebase", "emulators:start", "--only", "firestore", "--project", "demo-kel22-benchmark"]
