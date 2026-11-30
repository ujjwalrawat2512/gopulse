FROM golang:1.23-alpine AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -o /gopulse .

FROM alpine:3.20
RUN apk add --no-cache ca-certificates
WORKDIR /app
COPY --from=build /gopulse /app/gopulse
EXPOSE 8080
ENV GOPULSE_DB_PATH=/data/gopulse.db
VOLUME ["/data"]
ENTRYPOINT ["/app/gopulse"]
