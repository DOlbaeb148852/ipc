CFLAGS ?= -std=c11 -Wall -Wextra -O2

shm/shm: shm/shm.c
	$(CC) $(CFLAGS) -pthread -o $@ $< -lrt

clean:
	rm -f shm/shm
