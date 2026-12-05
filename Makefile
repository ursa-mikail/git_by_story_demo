# One word each:  make up | make down | make clean | make ports | make story
.PHONY: up down clean ports story
up:    ; ./up
down:  ; ./down
clean: ; ./clean
ports: ; @cat ports.md
story: ; @echo "Run:  source story/start.sh   then open chapters/00-start-here.md"
