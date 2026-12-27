/* Обмен через POSIX shared memory с семафорами: родитель и дочерний процесс. */
#define _POSIX_C_SOURCE 200809L
#include <fcntl.h>
#include <semaphore.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>

#define COUNT 3

struct shared {
    sem_t request;       /* в памяти есть новый запрос */
    sem_t reply;         /* в памяти есть ответ */
    char text[128];      /* пустая строка означает конец работы */
    size_t length;
};

int main(void)
{
    char name[64];
    snprintf(name, sizeof name, "/shm-demo-%ld", (long)getpid());
    int fd = shm_open(name, O_CREAT | O_EXCL | O_RDWR, 0600);
    if (fd < 0) { perror("shm_open"); return 1; }
    shm_unlink(name);    /* имя больше не нужно: утечки в /dev/shm не будет */
    if (ftruncate(fd, sizeof(struct shared)) < 0) { perror("ftruncate"); return 1; }
    struct shared *sh = mmap(NULL, sizeof *sh, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    close(fd);
    if (sh == MAP_FAILED) { perror("mmap"); return 1; }
    if (sem_init(&sh->request, 1, 0) || sem_init(&sh->reply, 1, 0)) { perror("sem_init"); return 1; }

    setvbuf(stdout, NULL, _IOLBF, 0);
    pid_t child = fork();
    if (child < 0) { perror("fork"); return 1; }

    if (child == 0) {
        for (;;) {
            if (sem_wait(&sh->request)) _exit(1);
            if (!sh->text[0]) _exit(0);
            printf("[потомок]  получил: %s\n", sh->text);
            sh->length = strlen(sh->text);
            sem_post(&sh->reply);
        }
    }

    const char *messages[COUNT] = { "hello", "shared memory", "12+30*2" };
    for (int i = 0; i < COUNT; i++) {
        snprintf(sh->text, sizeof sh->text, "%s", messages[i]);
        printf("[родитель] отправил: %s\n", messages[i]);
        sem_post(&sh->request);
        if (sem_wait(&sh->reply)) { perror("sem_wait"); return 1; }
        printf("[родитель] ответ: длина %zu байт\n", sh->length);
    }
    sh->text[0] = '\0';
    sem_post(&sh->request);
    int status = 0;
    waitpid(child, &status, 0);
    sem_destroy(&sh->request);
    sem_destroy(&sh->reply);
    munmap(sh, sizeof *sh);
    return WIFEXITED(status) ? WEXITSTATUS(status) : 1;
}
