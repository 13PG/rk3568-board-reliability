#define _POSIX_C_SOURCE 200809L

#include <errno.h>
#include <fcntl.h>
#include <linux/spi/spidev.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <time.h>
#include <unistd.h>

static int send_pulses(int fd)
{
    uint8_t mode = SPI_MODE_0;
    uint8_t bits = 8;
    uint32_t speed = 100000;

    if (ioctl(fd, SPI_IOC_WR_MODE, &mode) < 0 ||
        ioctl(fd, SPI_IOC_WR_BITS_PER_WORD, &bits) < 0 ||
        ioctl(fd, SPI_IOC_WR_MAX_SPEED_HZ, &speed) < 0) {
        perror("SPI setup");
        return EXIT_FAILURE;
    }

    const uint8_t tx[] = {0xAA, 0x55, 0xAA, 0x55};
    struct spi_ioc_transfer transfer = {
        .tx_buf = (uintptr_t)tx,
        .len = sizeof(tx),
        .speed_hz = speed,
        .bits_per_word = bits,
    };

    for (unsigned int index = 0; index < 50; ++index) {
        int count = ioctl(fd, SPI_IOC_MESSAGE(1), &transfer);
        if (count < 0) {
            perror("SPI transfer");
            return EXIT_FAILURE;
        }
        if (count != (int)sizeof(tx)) {
            fprintf(stderr, "SPI short transfer: %d bytes\n", count);
            return EXIT_FAILURE;
        }
        printf("transfer %u OK\n", index + 1);

        struct timespec remaining = {.tv_nsec = 100000000};
        while (nanosleep(&remaining, &remaining) < 0) {
            if (errno != EINTR) {
                perror("nanosleep");
                return EXIT_FAILURE;
            }
        }
    }
    return EXIT_SUCCESS;
}

int main(int argc, char **argv)
{
    if (argc > 2 || (argc == 2 && strcmp(argv[1], "--help") == 0)) {
        FILE *output = argc > 2 ? stderr : stdout;
        fprintf(output, "Usage: %s [spidev-device]\n", argv[0]);
        return argc > 2 ? EXIT_FAILURE : EXIT_SUCCESS;
    }
    const char *path = argc == 2 ? argv[1] : "/dev/spidev3.0";
    int fd = open(path, O_RDWR | O_CLOEXEC);
    if (fd < 0) {
        perror(path);
        return EXIT_FAILURE;
    }

    int result = send_pulses(fd);
    if (close(fd) < 0) {
        perror("close");
        return EXIT_FAILURE;
    }
    return result;
}
