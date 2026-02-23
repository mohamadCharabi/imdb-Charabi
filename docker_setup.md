# Docker Setup

To run the database, make sure Docker is installed and running, then run this command:

docker run -d --name imdb-postgres -p 5432:5432 \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=imdb \
  postgres:latest

To check its running:
docker ps

To stop it:
docker stop imdb-postgres

To start it again later:
docker start imdb-postgres
