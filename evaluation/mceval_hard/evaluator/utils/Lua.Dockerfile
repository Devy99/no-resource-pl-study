# Adapted from https://github.com/nuprl/MultiPL-E/blob/main/src/Dockerfile

FROM ubuntu:22.04
RUN apt-get update

RUN DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC apt-get -yq install tzdata build-essential wget
RUN apt-get install -yq lua5.1

RUN mkdir -p /usr/local/share/lua/5.1
COPY luaunit.lua /usr/local/share/lua/5.1/luaunit.lua