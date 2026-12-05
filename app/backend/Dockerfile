FROM golang:1.22-alpine
WORKDIR /src
COPY . .
RUN go mod tidy && go build -o /server .
EXPOSE 8080
CMD ["/server"]
